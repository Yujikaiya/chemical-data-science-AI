"""Unit tests for execute_code module with mock sandbox."""

from __future__ import annotations

from src.models import DataThread
from src.modules.execute_code import execute_code
from src.sandbox.interface import CodeExecutionResult

from tests.conftest import MockSandbox


class TestExecuteCode:
    def test_basic_execution(self, mock_sandbox: MockSandbox) -> None:
        dt = execute_code(
            sandbox=mock_sandbox,
            process_id="test",
            thread_id=0,
            code="print(1)",
            user_request="test request",
        )
        assert isinstance(dt, DataThread)
        assert dt.process_id == "test"
        assert dt.thread_id == 0
        assert dt.code == "print(1)"
        assert dt.user_request == "test request"
        assert dt.stdout == "mock output"
        assert dt.error is None

    def test_execution_with_error(self, mock_sandbox: MockSandbox) -> None:
        mock_sandbox.set_result(
            CodeExecutionResult(stdout="", stderr="err", error="NameError")
        )
        dt = execute_code(
            sandbox=mock_sandbox,
            process_id="p",
            thread_id=1,
            code="x",
        )
        assert dt.error == "NameError"
        assert dt.stderr == "err"

    def test_execution_with_results(self, mock_sandbox: MockSandbox) -> None:
        mock_sandbox.set_result(
            CodeExecutionResult(
                stdout="ok",
                results=[{"type": "png", "content": "b64data"}],
            )
        )
        dt = execute_code(
            sandbox=mock_sandbox,
            process_id="p",
            thread_id=0,
            code="plt.show()",
        )
        assert len(dt.results) == 1
        assert dt.results[0]["type"] == "png"
