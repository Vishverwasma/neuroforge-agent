from __future__ import annotations

import ast
import operator
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from neuroforge_agent.guardrails import GuardrailError, resolve_inside_workspace
from neuroforge_agent.schemas import ToolResult


class Tool(Protocol):
    name: str
    description: str

    def run(self, **kwargs: str) -> ToolResult:
        ...


class CalculatorTool:
    name = "calculator"
    description = "Safely evaluates arithmetic expressions."

    _operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def run(self, expression: str) -> ToolResult:
        try:
            value = self._eval(ast.parse(expression, mode="eval").body)
            return ToolResult(self.name, True, f"{expression} = {value}", {"value": value})
        except Exception as exc:  # noqa: BLE001 - returned as tool observation
            return ToolResult(self.name, False, f"Could not calculate expression: {exc}")

    def _eval(self, node: ast.AST) -> float:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in self._operators:
            return self._operators[type(node.op)](self._eval(node.left), self._eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in self._operators:
            return self._operators[type(node.op)](self._eval(node.operand))
        raise GuardrailError(f"Unsupported expression element: {type(node).__name__}")


class TextIntelligenceTool:
    name = "text_intelligence"
    description = "Summarizes text, extracts action items, and builds checklists."

    def run(self, text: str, mode: str = "summarize") -> ToolResult:
        if mode == "checklist":
            return ToolResult(self.name, True, self._checklist(text), {"mode": mode})
        if mode == "actions":
            return ToolResult(self.name, True, self._actions(text), {"mode": mode})
        return ToolResult(self.name, True, self._summary(text), {"mode": "summarize"})

    def _summary(self, text: str) -> str:
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        clean = [sentence.strip(" .") for sentence in sentences if sentence.strip()]
        if not clean:
            return "No summary available."
        if len(clean) <= 2:
            return "Summary: " + " ".join(clean)
        return "Summary: " + " ".join(clean[:2]) + f" ({len(clean) - 2} more points condensed.)"

    def _actions(self, text: str) -> str:
        candidates = re.split(r"[,.;]\s+|\band\b", text)
        actions = [
            item.strip(" .")
            for item in candidates
            if any(word in item.lower() for word in ["build", "create", "write", "test", "prepare"])
        ]
        if not actions:
            actions = ["Clarify the goal", "Break the work into steps", "Verify the result"]
        return "\n".join(f"- {action}" for action in actions[:8])

    def _checklist(self, text: str) -> str:
        topic = text.strip(" .")
        defaults = [
            f"Define the target outcome for {topic}",
            "Collect required inputs and constraints",
            "Create the first working version",
            "Run quality checks",
            "Document the final result",
        ]
        return "\n".join(f"- [ ] {item}" for item in defaults)


class KnowledgeTool:
    name = "knowledge_lookup"
    description = "Provides compact local knowledge for AI, Python, and interview preparation topics."

    knowledge = {
        "ai agent": "An AI agent combines planning, tools, memory, feedback, and evaluation to complete tasks.",
        "python": "Strong Python projects show packaging, tests, type-aware design, error handling, and documentation.",
        "resume": "Recruiters value projects with clear outcomes, architecture, tests, deployment notes, and measurable impact.",
        "interview": "Prepare with project storytelling, data structures, system design basics, and hands-on debugging practice.",
    }

    def run(self, query: str) -> ToolResult:
        query_terms = Counter(re.findall(r"[a-zA-Z]+", query.lower()))
        best_key = max(
            self.knowledge,
            key=lambda key: sum(query_terms[token] for token in key.split()),
        )
        return ToolResult(self.name, True, self.knowledge[best_key], {"matched_topic": best_key})


@dataclass
class FileWorkspaceTool:
    workspace: Path

    name = "file_workspace"
    description = "Reads and writes files inside a bounded workspace."

    def run(self, action: str, path: str, content: str = "") -> ToolResult:
        try:
            target = resolve_inside_workspace(self.workspace, path)
            if action == "write":
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
                return ToolResult(self.name, True, f"Wrote {target.name}", {"path": str(target)})
            if action == "read":
                return ToolResult(self.name, True, target.read_text(encoding="utf-8"), {"path": str(target)})
            return ToolResult(self.name, False, f"Unsupported file action: {action}")
        except Exception as exc:  # noqa: BLE001 - returned as tool observation
            return ToolResult(self.name, False, str(exc))


class ToolRegistry:
    def __init__(self, workspace: Path) -> None:
        self._tools: dict[str, Tool] = {
            "calculator": CalculatorTool(),
            "text_intelligence": TextIntelligenceTool(),
            "knowledge_lookup": KnowledgeTool(),
            "file_workspace": FileWorkspaceTool(workspace),
        }

    @property
    def names(self) -> list[str]:
        return sorted(self._tools)

    def run(self, name: str, **kwargs: str) -> ToolResult:
        tool = self._tools.get(name)
        if tool is None:
            return ToolResult(name, False, f"Unknown tool: {name}")
        return tool.run(**kwargs)
