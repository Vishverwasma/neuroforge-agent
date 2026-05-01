from pathlib import Path

from neuroforge_agent.tools import CalculatorTool, FileWorkspaceTool


def test_calculator_rejects_function_calls() -> None:
    result = CalculatorTool().run("__import__('os').system('echo unsafe')")

    assert not result.ok


def test_file_workspace_read_write(tmp_path: Path) -> None:
    tool = FileWorkspaceTool(tmp_path)
    written = tool.run("write", "demo/output.txt", "ok")
    read = tool.run("read", "demo/output.txt")

    assert written.ok
    assert read.ok
    assert read.output == "ok"
