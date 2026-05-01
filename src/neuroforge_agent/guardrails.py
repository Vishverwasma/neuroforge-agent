from __future__ import annotations

from pathlib import Path


class GuardrailError(ValueError):
    """Raised when user input or a tool request violates a safety rule."""


class PromptGuard:
    max_prompt_chars = 10_000

    def validate(self, prompt: str) -> str:
        normalized = " ".join(prompt.strip().split())
        if not normalized:
            raise GuardrailError("Prompt cannot be empty.")
        if len(normalized) > self.max_prompt_chars:
            raise GuardrailError(f"Prompt is too long. Limit: {self.max_prompt_chars} characters.")
        return normalized


def resolve_inside_workspace(workspace: Path, requested_path: str) -> Path:
    if not requested_path or requested_path.strip() in {".", ".."}:
        raise GuardrailError("A concrete file path is required.")

    root = workspace.resolve()
    target = (root / requested_path).resolve()

    try:
        target.relative_to(root)
    except ValueError as exc:
        raise GuardrailError("File access is limited to the configured workspace.") from exc

    return target
