from pathlib import Path

from neuroforge_agent import NeuroForgeAgent


def test_agent_calculates_expression(tmp_path: Path) -> None:
    agent = NeuroForgeAgent(workspace=tmp_path)
    result = agent.run("calculate 12 * (7 + 5)")

    assert result.evaluation.passed
    assert "144" in result.final_answer


def test_agent_creates_checklist(tmp_path: Path) -> None:
    agent = NeuroForgeAgent(workspace=tmp_path)
    result = agent.run("create a checklist for preparing for a machine learning interview")

    assert result.evaluation.passed
    assert "- [ ]" in result.final_answer


def test_agent_writes_only_inside_workspace(tmp_path: Path) -> None:
    agent = NeuroForgeAgent(workspace=tmp_path)
    result = agent.run("write file notes.txt with hello portfolio")

    assert result.evaluation.passed
    assert (tmp_path / "notes.txt").read_text(encoding="utf-8") == "hello portfolio"


def test_agent_blocks_path_escape(tmp_path: Path) -> None:
    agent = NeuroForgeAgent(workspace=tmp_path)
    result = agent.run("write file ../escape.txt with nope")

    assert not result.evaluation.passed
    assert "limited to the configured workspace" in result.final_answer
