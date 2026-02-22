"""Sandbox factory — creates the appropriate sandbox backend."""

from __future__ import annotations

import os

from src.sandbox.interface import CodeExecutionResult, SandboxInterface


def create_sandbox(backend: str | None = None) -> SandboxInterface:
    """Create a sandbox instance based on configuration.

    Args:
        backend: "e2b" or "local". Defaults to SANDBOX_BACKEND env var, then "e2b".
    """
    backend = backend or os.environ.get("SANDBOX_BACKEND", "e2b")

    if backend == "local":
        from src.sandbox.local_sandbox import LocalSandbox
        return LocalSandbox()
    elif backend == "e2b":
        from src.sandbox.e2b_sandbox import E2BSandbox
        return E2BSandbox()
    else:
        raise ValueError(f"Unknown sandbox backend: {backend}")


__all__ = ["create_sandbox", "CodeExecutionResult", "SandboxInterface"]
