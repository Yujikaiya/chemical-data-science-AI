from __future__ import annotations

from typing import TYPE_CHECKING, Union

from loguru import logger

from src.models import DataThread

if TYPE_CHECKING:
    from e2b_code_interpreter import Sandbox
    from src.sandbox.interface import SandboxInterface

def execute_code(
    sandbox: Union[Sandbox, SandboxInterface],
    process_id: str,
    thread_id: int,
    code: str,
    user_request: str | None = None,
    timeout: int = 1200,
) -> DataThread:
    execution = sandbox.run_code(code, timeout=timeout)
    logger.debug(f"{execution=}")

    # Support both E2B Execution objects and CodeExecutionResult
    if hasattr(execution, "logs"):
        # E2B Sandbox native result
        results = [
            {"type": "png", "content": r.png}
            if r.png
            else {"type": "raw", "content": r.text}
            for r in execution.results
        ]
        return DataThread(
            process_id=process_id,
            thread_id=thread_id,
            user_request=user_request,
            code=code,
            error=getattr(execution.error, "traceback", None),
            stderr="".join(execution.logs.stderr).strip(),
            stdout="".join(execution.logs.stdout).strip(),
            results=results,
        )
    else:
        # CodeExecutionResult from SandboxInterface
        return DataThread(
            process_id=process_id,
            thread_id=thread_id,
            user_request=user_request,
            code=code,
            error=execution.error,
            stderr=execution.stderr,
            stdout=execution.stdout,
            results=execution.results,
        )
