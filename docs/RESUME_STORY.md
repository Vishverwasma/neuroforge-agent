# Resume Story

## Project Name

NeuroForge Agent

## One-Line Resume Bullet

Built an offline-first Python AI agent that converts natural-language prompts into planned, tool-backed workflows with SQLite memory, safety guardrails, and automated self-evaluation.

## Interview Talking Points

- Designed an agent loop with prompt validation, deterministic planning, tool dispatch, answer synthesis, and run scoring.
- Implemented safe tools for arithmetic, text intelligence, local knowledge lookup, and bounded file operations.
- Added SQLite memory so the agent can store run history and reusable facts across sessions.
- Built guardrails around file paths and expression execution to avoid unsafe behavior.
- Added both `pytest` tests and a no-dependency verification script for environments where dev packages are unavailable.

## Strong Follow-Up Enhancements

- Add a hosted LLM planner adapter behind the existing `PlanStep` schema.
- Add a web dashboard for live traces, tool calls, and evaluation scores.
- Add a benchmark suite with task categories and score trends over time.
- Add Docker and CI once GitHub is configured.
