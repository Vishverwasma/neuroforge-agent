# Architecture

NeuroForge Agent uses a small agent loop that is easy to inspect in an interview:

1. `PromptGuard` validates and normalizes user input.
2. `LocalPlanner` converts the prompt into one or more typed `PlanStep` objects.
3. `ToolRegistry` dispatches each step to a bounded tool.
4. `NeuroForgeAgent` synthesizes tool observations into the final answer.
5. `RunEvaluator` checks completion quality and assigns a score.
6. `MemoryStore` saves run history in SQLite.

The most important design choice is offline determinism. The project can be tested without network access or API keys, which makes CI reliable. Hosted LLM providers can be added later by implementing a new planner that returns the same `PlanStep` schema.

## Safety Model

- Arithmetic uses Python AST parsing and only allows numeric operations.
- File access is resolved against a configured workspace and cannot escape it.
- There is no shell execution tool.
- Tool failures are observations, not crashes.

## Extension Points

- Add new tools by implementing `run(...) -> ToolResult` and registering it in `ToolRegistry`.
- Add hosted model planning by creating a planner adapter that emits `PlanStep` objects.
- Add benchmarks by feeding prompts into `NeuroForgeAgent.run(...)` and storing evaluation results.
