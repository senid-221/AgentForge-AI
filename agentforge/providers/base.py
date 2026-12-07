"""Provider-neutral request and response contracts.

Concrete provider adapters are responsible for credentials, retries, and
provider-specific payload formats. Secrets must never be stored in these models.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ModelRequest:
    model: str
    system_prompt: str
    user_prompt: str
    temperature: float = 0.2
    max_output_tokens: int = 4096

    def __post_init__(self) -> None:
        if not self.model.strip():
            raise ValueError("model is required")
        if not self.user_prompt.strip():
            raise ValueError("user_prompt is required")
        if not 0.0 <= self.temperature <= 2.0:
            raise ValueError("temperature must be between 0 and 2")
        if self.max_output_tokens < 1:
            raise ValueError("max_output_tokens must be positive")


@dataclass(frozen=True)
class ModelResponse:
    content: str
    provider: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    finish_reason: str | None = None


class ModelProvider(Protocol):
    """Minimal interface implemented by each supported model provider."""

    def generate(self, request: ModelRequest) -> ModelResponse:
        """Generate one response; adapters should raise typed errors on failure."""
        ...
