"""Sandbox interface protocol for code execution backends."""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable


@dataclass
class CodeExecutionResult:
    stdout: str = ""
    stderr: str = ""
    error: str | None = None
    results: list[dict] = field(default_factory=list)
    execution_count: int = 0


@runtime_checkable
class SandboxInterface(Protocol):
    def upload_file(self, remote_path: str, file_object: io.BytesIO) -> None:
        """Upload a file to the sandbox."""
        ...

    def run_code(self, code: str, timeout: int = 1200) -> CodeExecutionResult:
        """Execute Python code and return results."""
        ...

    def close(self) -> None:
        """Clean up sandbox resources."""
        ...
