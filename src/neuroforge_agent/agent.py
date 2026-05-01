from __future__ import annotations

import re
from pathlib import Path

from neuroforge_agent.evaluator import RunEvaluator
from neuroforge_agent.guardrails import PromptGuard
from neuroforge_agent.memory import MemoryStore
from neuroforge_agent.planner import LocalPlanner
from neuroforge_agent.schemas import AgentResult, ToolResult
from neuroforge_agent.tools import ToolRegistry


class NeuroForgeAgent:
    def __init__(self, workspace: Path | str = "agent_workspace", memory_path: Path | str | None = None) -> None:
        self.workspace = Path(workspace)
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.guard = PromptGuard()
        self.planner = LocalPlanner()
        self.tools = ToolRegistry(self.workspace)
        self.evaluator = RunEvaluator()
        self.memory = MemoryStore(Path(memory_path) if memory_path else self.workspace / "memory.sqlite3")

    def run(self, prompt: str) -> AgentResult:
        prompt = self.guard.validate(prompt)

        fact = self._parse_fact(prompt)
        if fact:
            self.memory.remember_fact(*fact)

        plan = self.planner.create_plan(prompt)
        tool_results = [self.tools.run(step.tool_call.name, **step.tool_call.arguments) for step in plan]
        final_answer = self._synthesize(prompt, tool_results)
        evaluation = self.evaluator.evaluate(plan, tool_results, final_answer)
        result = AgentResult(
            prompt=prompt,
            final_answer=final_answer,
            plan=plan,
            tool_results=tool_results,
            evaluation=evaluation,
        )
        self.memory.remember_result(result)
        return result

    def history(self, limit: int = 5) -> list[dict[str, str | float | bool]]:
        return self.memory.recent_runs(limit)

    def _parse_fact(self, prompt: str) -> tuple[str, str] | None:
        match = re.match(r"remember fact\s*:\s*(?P<value>.+)", prompt, flags=re.IGNORECASE)
        if not match:
            return None
        value = match.group("value").strip()
        key = value.split(":", 1)[0] if ":" in value else "user_preference"
        return key, value

    def _synthesize(self, prompt: str, results: list[ToolResult]) -> str:
        successful = [result for result in results if result.ok]
        failed = [result for result in results if not result.ok]

        lines = [f"Prompt understood: {prompt}", ""]
        if successful:
            lines.append("Completed work:")
            lines.extend(f"- {result.output}" for result in successful)
        if failed:
            lines.append("")
            lines.append("Issues found:")
            lines.extend(f"- {result.tool}: {result.output}" for result in failed)
        lines.append("")
        lines.append("Self-check: workflow completed with tool-backed observations.")
        return "\n".join(lines)
