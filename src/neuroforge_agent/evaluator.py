from __future__ import annotations

from neuroforge_agent.schemas import Evaluation, PlanStep, ToolResult


class RunEvaluator:
    def evaluate(self, plan: list[PlanStep], results: list[ToolResult], final_answer: str) -> Evaluation:
        issues: list[str] = []

        if not plan:
            issues.append("No plan was created.")
        if len(results) != len(plan):
            issues.append("Not every plan step produced a tool result.")

        failed_tools = [result.tool for result in results if not result.ok]
        if failed_tools:
            issues.append("Failed tools: " + ", ".join(failed_tools))

        if len(final_answer.strip()) < 10:
            issues.append("Final answer is too short to be useful.")

        score = 1.0
        score -= 0.25 * len(failed_tools)
        score -= 0.2 if len(results) != len(plan) else 0
        score -= 0.2 if len(final_answer.strip()) < 10 else 0
        score = max(0.0, round(score, 2))

        return Evaluation(score=score, passed=score >= 0.75 and not failed_tools, issues=issues)
