"""Multi Agent Eval — tests the full pipeline end-to-end with real API calls.

Tests the complete flow: plan → (code → execute → review) × N → report.
Uses LocalSandbox for code execution and real OpenAI API for LLM calls.

Run with:  pytest tests/eval/test_multi_agent.py -v -s --timeout=300
Skip with: pytest -m "not eval"
"""

from __future__ import annotations

import io
import os
import queue
import tempfile

import pytest

from src.llms.models.llm_response import LLMResponse
from src.models import DataThread, Plan, Program, Review, Task
from src.modules.describe_dataframe import describe_dataframe
from src.modules.execute_code import execute_code
from src.modules.generate_code import generate_code
from src.modules.generate_plan import generate_plan
from src.modules.generate_report import generate_report
from src.modules.generate_review import generate_review
from src.sandbox.local_sandbox import LocalSandbox
from src.web.pipeline import (
    _build_code_appendix,
    run_plan_generation,
    run_report_generation,
    run_single_task,
    start_in_thread,
)

pytestmark = pytest.mark.eval

MODEL = "gpt-4o-mini-2024-07-18"
DATA_FILE = "data/sample.csv"


@pytest.fixture(scope="module")
def data_info() -> str:
    with open(DATA_FILE, "rb") as f:
        return describe_dataframe(file_object=io.BytesIO(f.read()))


@pytest.fixture(scope="module")
def csv_bytes_real() -> bytes:
    with open(DATA_FILE, "rb") as f:
        return f.read()


# ---------------------------------------------------------------------------
# Multi-agent eval: Full pipeline (plan → tasks → report)
# ---------------------------------------------------------------------------

class TestFullPipelineEval:
    """End-to-end pipeline evaluation using the web pipeline functions."""

    def test_plan_then_single_task_then_report(
        self, data_info: str, csv_bytes_real: bytes
    ) -> None:
        """Run the complete pipeline: plan → execute one task → report."""
        progress_q: queue.Queue = queue.Queue()

        # --- Step 1: Generate Plan ---
        run_plan_generation(
            data_info=data_info,
            user_goal="scoreカラムの基本的な分析を行ってください",
            model=MODEL,
            progress_queue=progress_q,
        )

        messages = _drain(progress_q)
        plan_msgs = [m for m in messages if m[0] == "plan_ready"]
        assert len(plan_msgs) == 1, "Plan should be generated"
        plan: Plan = plan_msgs[0][1]
        assert isinstance(plan, Plan)
        assert len(plan.tasks) >= 1

        # --- Step 2: Execute first task ---
        sandbox = LocalSandbox()
        try:
            run_single_task(
                task_index=0,
                task_hypothesis=plan.tasks[0].hypothesis,
                data_info=data_info,
                user_goal="scoreの分析",
                csv_bytes=csv_bytes_real,
                model=MODEL,
                progress_queue=progress_q,
                sandbox=sandbox,
                n_trial=2,
            )
        finally:
            sandbox.close()

        messages = _drain(progress_q)
        task_msgs = [m for m in messages if m[0] == "task_complete"]
        assert len(task_msgs) == 1, "Task should complete"
        dt: DataThread = task_msgs[0][1]["data_thread"]
        assert dt.code is not None
        assert dt.observation is not None

        # --- Step 3: Generate Report ---
        with tempfile.TemporaryDirectory() as output_dir:
            run_report_generation(
                data_info=data_info,
                user_goal="scoreの分析レポート",
                task_results=[dt],
                model=MODEL,
                output_dir=output_dir,
                progress_queue=progress_q,
                plan=plan,
            )

            messages = _drain(progress_q)
            report_msgs = [m for m in messages if m[0] == "report_ready"]
            assert len(report_msgs) == 1, "Report should be generated"
            report_text: str = report_msgs[0][1]
            assert len(report_text) > 50
            assert "## Appendix: Analysis Code" in report_text

            # Verify report.md was saved
            assert os.path.exists(os.path.join(output_dir, "report.md"))


class TestMultiTaskPipelineEval:
    """Test executing multiple tasks sequentially."""

    def test_two_task_execution(
        self, data_info: str, csv_bytes_real: bytes
    ) -> None:
        """Execute two tasks in sequence and verify both complete."""
        progress_q: queue.Queue = queue.Queue()

        tasks_to_run = [
            "scoreの平均値と中央値を計算してください",
            "scoreの分布をヒストグラムで表示してください",
        ]

        completed_threads: list[DataThread] = []

        for i, hypothesis in enumerate(tasks_to_run):
            sandbox = LocalSandbox()
            try:
                run_single_task(
                    task_index=i,
                    task_hypothesis=hypothesis,
                    data_info=data_info,
                    user_goal="scoreの分析",
                    csv_bytes=csv_bytes_real,
                    model=MODEL,
                    progress_queue=progress_q,
                    sandbox=sandbox,
                    n_trial=2,
                )
            finally:
                sandbox.close()

            messages = _drain(progress_q)
            task_msgs = [m for m in messages if m[0] == "task_complete"]
            assert len(task_msgs) == 1, f"Task {i} should complete"
            completed_threads.append(task_msgs[0][1]["data_thread"])

        assert len(completed_threads) == 2
        for dt in completed_threads:
            assert dt.code is not None
            assert dt.observation is not None


class TestPipelineWithThreads:
    """Test the pipeline using background threads (as the web app does)."""

    def test_threaded_plan_generation(self, data_info: str) -> None:
        progress_q: queue.Queue = queue.Queue()

        thread = start_in_thread(
            run_plan_generation,
            data_info=data_info,
            user_goal="scoreの分析計画",
            model=MODEL,
            progress_queue=progress_q,
        )
        thread.join(timeout=120)
        assert not thread.is_alive(), "Thread should complete within timeout"

        messages = _drain(progress_q)
        plan_msgs = [m for m in messages if m[0] == "plan_ready"]
        assert len(plan_msgs) == 1
        assert isinstance(plan_msgs[0][1], Plan)


class TestPipelineQualityEval:
    """Evaluate the quality of multi-agent outputs."""

    def test_plan_relevance(self, data_info: str) -> None:
        """Plan tasks should be relevant to the user's goal."""
        response = generate_plan(
            data_info=data_info,
            user_request="scoreと曜日(weekday)の関係を分析してください",
            model=MODEL,
        )
        plan = response.content
        assert isinstance(plan, Plan)

        # At least one task should reference score or weekday
        all_hypotheses = " ".join(t.hypothesis.lower() for t in plan.tasks)
        assert "score" in all_hypotheses or "weekday" in all_hypotheses, (
            f"Plan tasks should relate to the request. Hypotheses: {all_hypotheses}"
        )

    def test_report_contains_analysis(self, data_info: str) -> None:
        """Generated report should contain substantive content."""
        # Create a minimal data thread
        dt = DataThread(
            process_id="eval",
            thread_id=0,
            user_request="score analysis",
            code="print(df['score'].describe())",
            stdout="count    100\nmean     52.3\nstd      15.2\nmin      10.0\nmax      95.0",
            stderr="",
            error=None,
            is_completed=True,
            observation="Summary statistics computed successfully.",
            results=[],
        )

        with tempfile.TemporaryDirectory() as output_dir:
            response = generate_report(
                data_info=data_info,
                user_request="scoreの分析レポートを作成してください",
                process_data_threads=[dt],
                model=MODEL,
                output_dir=output_dir,
            )
            report = response.content
            assert isinstance(report, str)
            assert len(report) > 100
            # Report should contain markdown structure
            assert "#" in report

    def test_appendix_correctly_built(self) -> None:
        """Appendix should be deterministically added to the report."""
        plan = Plan(
            purpose="test",
            archivement="test",
            tasks=[
                Task(hypothesis="H1: Scores vary by day", purpose="P1",
                     description="D1", chart_type="Bar"),
                Task(hypothesis="H2: Score distribution", purpose="P2",
                     description="D2", chart_type="Histogram"),
            ],
        )
        threads = [
            DataThread(
                process_id="p", thread_id=0, user_request="r",
                code="# analysis code 1",
            ),
            DataThread(
                process_id="p", thread_id=1, user_request="r",
                code="# analysis code 2",
            ),
        ]
        appendix = _build_code_appendix(threads, plan)
        assert "H1: Scores vary by day" in appendix
        assert "H2: Score distribution" in appendix
        assert "# analysis code 1" in appendix
        assert "# analysis code 2" in appendix


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _drain(q: queue.Queue) -> list[tuple[str, object]]:
    """Drain all messages from a queue."""
    messages = []
    while not q.empty():
        messages.append(q.get_nowait())
    return messages
