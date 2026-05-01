from __future__ import annotations

import re

from neuroforge_agent.schemas import PlanStep, ToolCall


class LocalPlanner:
    """Deterministic planner that makes the project useful without API keys."""

    math_pattern = re.compile(r"[-+*/().\d\s]+")
    write_pattern = re.compile(
        r"(?:write|create)\s+(?:a\s+)?(?:file\s+)?(?P<path>[\w./\\-]+)\s+(?:with|containing)\s+(?P<content>.+)",
        re.IGNORECASE,
    )

    def create_plan(self, prompt: str) -> list[PlanStep]:
        lowered = prompt.lower()
        steps: list[PlanStep] = []

        write_match = self.write_pattern.search(prompt)
        if write_match:
            steps.append(
                PlanStep(
                    "Write requested content inside the safe workspace",
                    ToolCall(
                        "file_workspace",
                        {
                            "action": "write",
                            "path": write_match.group("path"),
                            "content": write_match.group("content").strip(),
                        },
                    ),
                )
            )

        expression = self._extract_expression(prompt)
        if expression and any(op in expression for op in "+-*/"):
            steps.append(
                PlanStep(
                    "Calculate the requested numeric result",
                    ToolCall("calculator", {"expression": expression}),
                )
            )

        if any(word in lowered for word in ["summarize", "summary", "condense"]):
            steps.append(
                PlanStep(
                    "Summarize the supplied text",
                    ToolCall("text_intelligence", {"text": self._strip_instruction(prompt), "mode": "summarize"}),
                )
            )

        if any(word in lowered for word in ["checklist", "prepare", "plan for"]):
            steps.append(
                PlanStep(
                    "Create an execution checklist",
                    ToolCall("text_intelligence", {"text": self._strip_instruction(prompt), "mode": "checklist"}),
                )
            )

        if any(word in lowered for word in ["action item", "todo", "next step"]):
            steps.append(
                PlanStep(
                    "Extract action items",
                    ToolCall("text_intelligence", {"text": self._strip_instruction(prompt), "mode": "actions"}),
                )
            )

        if not steps:
            steps.append(
                PlanStep(
                    "Look up compact local knowledge and synthesize an answer",
                    ToolCall("knowledge_lookup", {"query": prompt}),
                )
            )

        return steps

    def _extract_expression(self, prompt: str) -> str:
        candidate = prompt
        for marker in ["calculate", "compute", "solve", "score:"]:
            candidate = re.sub(marker, "", candidate, flags=re.IGNORECASE)
        matches = [match.group().strip() for match in self.math_pattern.finditer(candidate)]
        matches = [match for match in matches if len(match) >= 3 and any(char.isdigit() for char in match)]
        return max(matches, key=len, default="")

    def _strip_instruction(self, prompt: str) -> str:
        return re.sub(r"^(summarize|summary|create|make|prepare|checklist for)\s*:?\s*", "", prompt, flags=re.I)
