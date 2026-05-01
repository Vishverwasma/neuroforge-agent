from __future__ import annotations

import argparse
from pathlib import Path

from neuroforge_agent.agent import NeuroForgeAgent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="neuroforge",
        description="Offline-first AI task agent with planning, tools, memory, and evals.",
    )
    parser.add_argument("prompt", nargs="*", help="Task prompt. Use 'history' to inspect recent runs.")
    parser.add_argument("--workspace", default="agent_workspace", help="Bounded workspace for files and memory.")
    parser.add_argument("--history-limit", type=int, default=5, help="Number of history rows to display.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    prompt = " ".join(args.prompt).strip()
    agent = NeuroForgeAgent(workspace=Path(args.workspace))

    if prompt.lower() == "history":
        rows = agent.history(args.history_limit)
        if not rows:
            print("No previous runs found.")
            return 0
        for row in rows:
            print(f"{row['created_at']} | score={row['score']} | {row['prompt']}")
        return 0

    if not prompt:
        parser.print_help()
        return 2

    result = agent.run(prompt)
    print(result.final_answer)
    print(f"\nEvaluation: score={result.evaluation.score} passed={result.evaluation.passed}")
    if result.evaluation.issues:
        print("Issues:")
        for issue in result.evaluation.issues:
            print(f"- {issue}")
    return 0 if result.evaluation.passed else 1
