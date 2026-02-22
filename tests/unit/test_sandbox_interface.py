"""Unit tests for sandbox interface and MockSandbox."""

from __future__ import annotations

import io

from src.sandbox.interface import CodeExecutionResult, SandboxInterface

from tests.conftest import MockSandbox


class TestCodeExecutionResult:
    def test_defaults(self) -> None:
        result = CodeExecutionResult()
        assert result.stdout == ""
        assert result.stderr == ""
        assert result.error is None
        assert result.results == []
        assert result.execution_count == 0

    def test_with_error(self) -> None:
        result = CodeExecutionResult(
            stderr="traceback...", error="NameError: x"
        )
        assert result.error == "NameError: x"

    def test_with_png_result(self) -> None:
        result = CodeExecutionResult(
            results=[{"type": "png", "content": "base64data"}]
        )
        assert len(result.results) == 1
        assert result.results[0]["type"] == "png"


class TestMockSandbox:
    def test_implements_protocol(self, mock_sandbox: MockSandbox) -> None:
        assert isinstance(mock_sandbox, SandboxInterface)

    def test_upload_file(self, mock_sandbox: MockSandbox) -> None:
        data = b"hello,world\n1,2"
        mock_sandbox.upload_file("/data.csv", io.BytesIO(data))
        assert "/data.csv" in mock_sandbox.uploaded_files
        assert mock_sandbox.uploaded_files["/data.csv"] == data

    def test_run_code(self, mock_sandbox: MockSandbox) -> None:
        result = mock_sandbox.run_code("print('hi')")
        assert result.stdout == "mock output"
        assert mock_sandbox.executed_code == ["print('hi')"]

    def test_execution_count_increments(self, mock_sandbox: MockSandbox) -> None:
        mock_sandbox.run_code("a=1")
        mock_sandbox.run_code("b=2")
        assert mock_sandbox.run_code("c=3").execution_count == 3

    def test_close(self, mock_sandbox: MockSandbox) -> None:
        mock_sandbox.close()
        assert mock_sandbox.closed is True

    def test_set_result(self, mock_sandbox: MockSandbox) -> None:
        custom = CodeExecutionResult(stdout="custom", error="err")
        mock_sandbox.set_result(custom)
        result = mock_sandbox.run_code("x")
        assert result.stdout == "custom"
        assert result.error == "err"
