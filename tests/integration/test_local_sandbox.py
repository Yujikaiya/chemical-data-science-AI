"""Integration tests for LocalSandbox (real subprocess execution)."""

from __future__ import annotations

import io
import os

import pytest

from src.sandbox.local_sandbox import LocalSandbox


@pytest.fixture()
def sandbox() -> LocalSandbox:
    sb = LocalSandbox()
    yield sb
    sb.close()


class TestLocalSandboxExecution:
    def test_simple_print(self, sandbox: LocalSandbox) -> None:
        result = sandbox.run_code("print('hello world')")
        assert result.stdout == "hello world"
        assert result.error is None

    def test_error_handling(self, sandbox: LocalSandbox) -> None:
        result = sandbox.run_code("raise ValueError('test error')")
        assert result.error is not None
        assert "ValueError" in result.error

    def test_state_accumulation(self, sandbox: LocalSandbox) -> None:
        """Variables defined in earlier runs should be available later."""
        sandbox.run_code("x = 42")
        result = sandbox.run_code("print(x)")
        assert "42" in result.stdout

    def test_timeout(self, sandbox: LocalSandbox) -> None:
        result = sandbox.run_code("import time; time.sleep(10)", timeout=1)
        assert result.error is not None
        assert "timed out" in result.error.lower()

    def test_execution_count(self, sandbox: LocalSandbox) -> None:
        r1 = sandbox.run_code("a = 1")
        r2 = sandbox.run_code("b = 2")
        assert r1.execution_count == 1
        assert r2.execution_count == 2


class TestLocalSandboxFileUpload:
    def test_upload_and_read(self, sandbox: LocalSandbox) -> None:
        csv_data = b"a,b\n1,2\n3,4"
        sandbox.upload_file("/home/data.csv", io.BytesIO(csv_data))
        result = sandbox.run_code(
            "import pandas as pd\n"
            "df = pd.read_csv('/home/data.csv')\n"
            "print(len(df))"
        )
        assert "2" in result.stdout

    def test_upload_creates_file(self, sandbox: LocalSandbox) -> None:
        sandbox.upload_file("/remote/test.csv", io.BytesIO(b"x\n1"))
        # File should exist in workdir
        local_path = os.path.join(sandbox._workdir, "test.csv")
        assert os.path.exists(local_path)


class TestLocalSandboxPreprocessing:
    def test_plt_show_saves_png(self, sandbox: LocalSandbox) -> None:
        """plt.show() should be converted to savefig, producing a PNG result."""
        code = (
            "import matplotlib\n"
            "matplotlib.use('Agg')\n"
            "import matplotlib.pyplot as plt\n"
            "plt.figure()\n"
            "plt.plot([1,2,3])\n"
            "plt.show()\n"
        )
        result = sandbox.run_code(code)
        assert result.error is None
        assert len(result.results) >= 1
        assert result.results[0]["type"] == "png"

    def test_pip_install_conversion(self, sandbox: LocalSandbox) -> None:
        """!pip install should be converted to subprocess call."""
        processed = sandbox._preprocess_code("!pip install numpy")
        assert "subprocess" in processed
        assert "pip" in processed


class TestLocalSandboxCleanup:
    def test_close_removes_workdir(self) -> None:
        sb = LocalSandbox()
        workdir = sb._workdir
        assert os.path.exists(workdir)
        sb.close()
        assert not os.path.exists(workdir)
