from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class PlanStep:
    goal: str
    tool_call: ToolCall


@dataclass(frozen=True)
class ToolResult:
    tool: str
    ok: bool
    output: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Evaluation:
    score: float
    passed: bool
    issues: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class AgentResult:
    prompt: str
    final_answer: str
    plan: list[PlanStep]
    tool_results: list[ToolResult]
    evaluation: Evaluation
    run_id: str = field(default_factory=lambda: uuid4().hex)
    created_at: str = field(default_factory=utc_now)
