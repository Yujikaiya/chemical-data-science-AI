"""E2B Sandbox adapter implementing SandboxInterface."""

from __future__ import annotations

import io

from e2b_code_interpreter import Sandbox

from src.sandbox.interface import CodeExecutionResult


class E2BSandbox:
    """Wraps the E2B Sandbox to conform to SandboxInterface."""

    def __init__(self, timeout: int = 300) -> None:
        self._sandbox = Sandbox(timeout=timeout)

    def upload_file(self, remote_path: str, file_object: io.BytesIO) -> None:
        self._sandbox.files.write(remote_path, file_object)

    def run_code(self, code: str, timeout: int = 1200) -> CodeExecutionResult:
        execution = self._sandbox.run_code(code, timeout=timeout)

        results = []
        for r in execution.results:
            if r.png:
                results.append({"type": "png", "content": r.png})
            elif r.text:
                results.append({"type": "raw", "content": r.text})

        return CodeExecutionResult(
            stdout="".join(execution.logs.stdout).strip(),
            stderr="".join(execution.logs.stderr).strip(),
            error=getattr(execution.error, "traceback", None),
            results=results,
            execution_count=execution.execution_count,
        )

    def close(self) -> None:
        self._sandbox.kill()
