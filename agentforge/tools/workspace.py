"""Minimal path-confined workspace file adapter; no shell execution is provided."""
from __future__ import annotations

from pathlib import Path


class WorkspaceError(ValueError):
    """Raised when a workspace operation violates its path or size limits."""


class Workspace:
    def __init__(self, root: str | Path, *, max_file_bytes: int = 1_000_000) -> None:
        if max_file_bytes < 1:
            raise ValueError("max_file_bytes must be positive")
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.max_file_bytes = max_file_bytes

    def resolve(self, relative_path: str) -> Path:
        candidate = Path(relative_path)
        if not relative_path.strip() or candidate.is_absolute():
            raise WorkspaceError("A non-empty relative path is required.")
        resolved = (self.root / candidate).resolve()
        if resolved == self.root or self.root not in resolved.parents:
            raise WorkspaceError("Path escapes the workspace root.")
        return resolved

    def read_text(self, relative_path: str) -> str:
        path = self.resolve(relative_path)
        if not path.is_file():
            raise FileNotFoundError(relative_path)
        if path.stat().st_size > self.max_file_bytes:
            raise WorkspaceError("File exceeds the configured size limit.")
        return path.read_text(encoding="utf-8")

    def write_text(self, relative_path: str, content: str) -> Path:
        if not isinstance(content, str):
            raise TypeError("Workspace content must be text.")
        if len(content.encode("utf-8")) > self.max_file_bytes:
            raise WorkspaceError("Content exceeds the configured size limit.")
        path = self.resolve(relative_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        # Resolve again after creating parent directories to catch existing symlinks.
        path = self.resolve(relative_path)
        path.write_text(content, encoding="utf-8")
        return path
