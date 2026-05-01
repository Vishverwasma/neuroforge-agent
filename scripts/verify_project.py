from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroforge_agent import NeuroForgeAgent  # noqa: E402
from neuroforge_agent.tools import CalculatorTool  # noqa: E402


def check(name: str, condition: bool, detail: str = "") -> None:
    if not condition:
        message = f"FAILED: {name}"
        if detail:
            message += f" | {detail}"
        raise AssertionError(message)
    print(f"PASS: {name}")


def main() -> int:
    workspace = Path(tempfile.mkdtemp(prefix="neuroforge-verify-"))
    try:
        agent = NeuroForgeAgent(workspace=workspace)

        result = agent.run("calculate 12 * (7 + 5)")
        check("calculator task passes", result.evaluation.passed)
        check("calculator output is correct", "144" in result.final_answer)

        result = agent.run("summarize: AI agents plan, use tools, remember context, and verify work.")
        check("summary task passes", result.evaluation.passed)
        check("summary output is useful", "Summary:" in result.final_answer)

        result = agent.run("create a checklist for preparing for a machine learning interview")
        check("checklist task passes", result.evaluation.passed)
        check("checklist contains boxes", "- [ ]" in result.final_answer)

        result = agent.run("write file notes.txt with hello portfolio")
        check("file write task passes", result.evaluation.passed)
        check("file write content matches", (workspace / "notes.txt").read_text() == "hello portfolio")

        result = agent.run("write file ../escape.txt with blocked")
        check("path escape is blocked", not result.evaluation.passed)
        check("path escape explains risk", "limited to the configured workspace" in result.final_answer)

        unsafe = CalculatorTool().run("__import__('os').system('echo unsafe')")
        check("calculator rejects code execution", not unsafe.ok)

        history = agent.history(limit=3)
        check("memory stores run history", len(history) == 3)

        print("All 12 verification checks passed.")
        return 0
    finally:
        shutil.rmtree(workspace, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
