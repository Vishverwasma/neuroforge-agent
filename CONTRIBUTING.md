# Contributing

Thanks for improving NeuroForge Agent.

## Local Checks

```powershell
$env:PYTHONPATH="src"
python scripts/verify_project.py
python -m pytest
```

The verification script is the minimum required check because it works with only the Python standard library.

## Development Notes

- Keep tools deterministic and easy to test.
- Return `ToolResult` objects instead of raising from normal tool failures.
- Keep file operations inside the configured workspace.
- Add or update verification coverage when behavior changes.
