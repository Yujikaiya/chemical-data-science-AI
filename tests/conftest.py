"""Shared test fixtures used across unit, integration, and eval tests."""

from __future__ import annotations

import io
import queue
from dataclasses import dataclass, field
from unittest.mock import MagicMock

import pytest

from src.llms.models.llm_response import LLMResponse
from src.models import DataThread, Plan, Program, Review, Task
from src.sandbox.interface import CodeExecutionResult, SandboxInterface


# ---------------------------------------------------------------------------
# Sample CSV data
# ---------------------------------------------------------------------------

SAMPLE_CSV = (
    "id,name,score,weekday\n"
    "1,Alice,85,Monday\n"
    "2,Bob,72,Tuesday\n"
    "3,Charlie,91,Wednesday\n"
    "4,Diana,68,Thursday\n"
    "5,Eve,95,Friday\n"
)


@pytest.fixture()
def csv_bytes() -> bytes:
    return SAMPLE_CSV.encode()


@pytest.fixture()
def csv_file_obj() -> io.BytesIO:
    return io.BytesIO(SAMPLE_CSV.encode())


# ---------------------------------------------------------------------------
# Model fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def sample_task() -> Task:
    return Task(
        hypothesis="Higher scores are observed on Fridays.",
        purpose="Verify score variation by weekday.",
        description="Compare mean scores across weekdays using a bar chart.",
        chart_type="Bar chart",
    )


@pytest.fixture()
def sample_plan(sample_task: Task) -> Plan:
    task2 = Task(
        hypothesis="Score distribution is normal.",
        purpose="Understand overall score distribution.",
        description="Plot histogram of scores and run Shapiro-Wilk test.",
        chart_type="Histogram",
    )
    return Plan(
        purpose="Analyse score patterns",
        archivement="Identify key factors affecting score",
        tasks=[sample_task, task2],
    )


@pytest.fixture()
def sample_data_thread() -> DataThread:
    return DataThread(
        process_id="test-0",
        thread_id=0,
        user_request="Analyse scores",
        code="import pandas as pd\nprint(df.describe())",
        stdout="count    5\nmean    82.2",
        stderr="",
        error=None,
        is_completed=True,
        observation="Task completed successfully with summary stats.",
        results=[],
    )


@pytest.fixture()
def sample_data_thread_with_image() -> DataThread:
    """DataThread containing a tiny valid PNG (1x1 red pixel)."""
    # Minimal valid PNG (1x1 red pixel, base64-encoded)
    import base64

    # 1x1 red PNG
    png_bytes = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
        b"\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00"
        b"\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00"
        b"\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    b64_content = base64.b64encode(png_bytes).decode()
    return DataThread(
        process_id="test-0",
        thread_id=0,
        user_request="Plot scores",
        code="import matplotlib.pyplot as plt\nplt.bar(x, y)\nplt.show()",
        stdout="",
        stderr="",
        error=None,
        is_completed=True,
        observation="Chart generated successfully.",
        results=[{"type": "png", "content": b64_content}],
    )


@pytest.fixture()
def sample_program() -> Program:
    return Program(
        achievement_condition="Generate summary statistics",
        execution_plan="1. Load data 2. Compute describe()",
        code="import pandas as pd\ndf = pd.read_csv('data.csv')\nprint(df.describe())",
    )


@pytest.fixture()
def sample_review() -> Review:
    return Review(
        observation="Code executed successfully and produced summary statistics.",
        is_completed=True,
    )


# ---------------------------------------------------------------------------
# Mock sandbox
# ---------------------------------------------------------------------------

class MockSandbox:
    """In-memory sandbox for testing that implements SandboxInterface protocol."""

    def __init__(self) -> None:
        self.uploaded_files: dict[str, bytes] = {}
        self.executed_code: list[str] = []
        self.closed = False
        self._result = CodeExecutionResult(
            stdout="mock output",
            stderr="",
            error=None,
            results=[],
            execution_count=0,
        )

    def upload_file(self, remote_path: str, file_object: io.BytesIO) -> None:
        file_object.seek(0)
        self.uploaded_files[remote_path] = file_object.read()

    def run_code(self, code: str, timeout: int = 1200) -> CodeExecutionResult:
        self.executed_code.append(code)
        self._result.execution_count += 1
        return self._result

    def close(self) -> None:
        self.closed = True

    def set_result(self, result: CodeExecutionResult) -> None:
        """Configure what run_code returns."""
        self._result = result


@pytest.fixture()
def mock_sandbox() -> MockSandbox:
    return MockSandbox()


# ---------------------------------------------------------------------------
# Mock LLM response helpers
# ---------------------------------------------------------------------------

def make_llm_response(content: object, cost: float = 0.001) -> LLMResponse:
    """Create a minimal LLMResponse for testing."""
    return LLMResponse(
        messages=[],
        content=content,
        model="gpt-4o-mini-2024-07-18",
        created_at=1700000000,
        input_tokens=100,
        output_tokens=50,
        cost=cost,
    )


@pytest.fixture()
def progress_queue() -> queue.Queue:
    return queue.Queue()
