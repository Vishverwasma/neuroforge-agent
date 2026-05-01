# NeuroForge Agent

NeuroForge Agent is an offline-first Python AI agent that turns a short prompt into a planned, tool-backed workflow. It is built as a resume-ready project: clean package structure, deterministic tests, persistent memory, task tools, guardrails, and an evaluation layer that checks every run before returning the final response.

The project is intentionally usable without API keys. A deterministic local planner handles common tasks, while the architecture leaves a clear extension point for hosted LLM providers.

## Why this looks good on a resume

- Agentic workflow: prompt intake, planning, execution, observation, synthesis, and scoring.
- Tool system: calculator, text intelligence, checklist generation, file workspace, and local knowledge lookup.
- Durable memory: SQLite-backed run history and reusable facts.
- Guardrails: path safety, shell-free execution, input validation, and recoverable tool errors.
- Evals: every task gets a confidence score, issue list, and completion checks.
- Production shape: CLI entrypoint, typed dataclasses, tests, docs, examples, and no hidden services.

## Quick start

```powershell
cd neuroforge-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m neuroforge_agent "summarize: Python agents plan, use tools, remember context, and verify work."
```

No install path:

```powershell
cd neuroforge-agent
$env:PYTHONPATH="src"
python -m neuroforge_agent "calculate 12 * (7 + 5)"
```

## CLI examples

```powershell
python -m neuroforge_agent "calculate compound score: (92 + 88 + 95) / 3"
python -m neuroforge_agent "create a checklist for preparing for a machine learning interview"
python -m neuroforge_agent "remember fact: I prefer Python backend AI roles"
python -m neuroforge_agent history
```

Write files safely inside a workspace:

```powershell
python -m neuroforge_agent --workspace ./agent_workspace "write file demo.txt with NeuroForge can write bounded files safely."
```

## Architecture

```text
User prompt
   |
   v
PromptGuard -> LocalPlanner -> ToolRegistry -> Tool results
   |              |                 |
   |              v                 v
   |          MemoryStore       Evaluator
   |              |                 |
   +--------------+-----------------+
                  v
             Final response
```

## Verification

```powershell
$env:PYTHONPATH="src"
python scripts/verify_project.py
python -m neuroforge_agent "calculate 2 + 2"
python -m neuroforge_agent --workspace ./agent_workspace "write file status.txt with verified"
```

If you install the optional development dependencies, you can also run:

```powershell
python -m pytest
```

## Roadmap

- Add a web UI for live agent traces.
- Add OpenAI, Anthropic, or local Ollama planner adapters.
- Add benchmark datasets for task completion quality.
- Add sandboxed browser automation as a separate tool plugin.
