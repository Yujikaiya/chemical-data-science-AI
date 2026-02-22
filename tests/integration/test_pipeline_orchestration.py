"""Integration tests for pipeline orchestration (mock LLM, real queue)."""

from __future__ import annotations

import io
import queue
from unittest.mock import patch

import pytest

from src.llms.models.llm_response import LLMResponse
from src.models import DataThread, Plan, Program, Review, Task
from src.sandbox.interface import CodeExecutionResult
from src.web.pipeline import (
    _build_code_appendix,
    run_plan_generation,
    run_report_generation,
    run_single_task,
)

from tests.conftest import MockSandbox, make_llm_response


class TestRunPlanGeneration:
    @patch("src.web.pipeline.generate_plan")
    def test_plan_posted_to_queue(self, mock_gen: object, progress_queue: queue.Queue) -> None:
        plan = Plan(
            purpose="test", archivement="test",
            tasks=[Task(
                hypothesis="H1", purpose="P1",
                description="D1", chart_type="Bar",
            )],
        )
        mock_gen.return_value = make_llm_response(plan, cost=0.01)

        run_plan_generation(
            data_info="test data",
            user_goal="analyse scores",
            model="gpt-4o-mini-2024-07-18",
            progress_queue=progress_queue,
        )

        messages = []
        while not progress_queue.empty():
            messages.append(progress_queue.get_nowait())

        types = [m[0] for m in messages]
        assert "status" in types
        assert "cost" in types
        assert "plan_ready" in types

        plan_msg = next(m for m in messages if m[0] == "plan_ready")
        assert isinstance(plan_msg[1], Plan)

    @patch("src.web.pipeline.generate_plan")
    def test_plan_with_feedback(self, mock_gen: object, progress_queue: queue.Queue) -> None:
        plan = Plan(
            purpose="test", archivement="test",
            tasks=[Task(hypothesis="H", purpose="P", description="D", chart_type="C")],
        )
        mock_gen.return_value = make_llm_response(plan)

        run_plan_generation(
            data_info="data",
            user_goal="goal",
            model="gpt-4o-mini-2024-07-18",
            progress_queue=progress_queue,
            feedback="add correlation analysis",
        )

        # Verify the generate_plan call included feedback in the request
        call_kwargs = mock_gen.call_args[1]
        assert "add correlation analysis" in call_kwargs["user_request"]

    @patch("src.web.pipeline.generate_plan")
    def test_error_posted_to_queue(self, mock_gen: object, progress_queue: queue.Queue) -> None:
        mock_gen.side_effect = RuntimeError("API down")

        run_plan_generation(
            data_info="data",
            user_goal="goal",
            model="gpt-4o-mini-2024-07-18",
            progress_queue=progress_queue,
        )

        messages = []
        while not progress_queue.empty():
            messages.append(progress_queue.get_nowait())
        error_msgs = [m for m in messages if m[0] == "error"]
        assert len(error_msgs) == 1
        assert "API down" in error_msgs[0][1]


class TestRunSingleTask:
    @patch("src.web.pipeline.generate_review")
    @patch("src.web.pipeline.generate_code")
    def test_task_complete_on_first_attempt(
        self, mock_code: object, mock_review: object,
        progress_queue: queue.Queue,
        mock_sandbox: MockSandbox,
    ) -> None:
        program = Program(
            achievement_condition="done",
            execution_plan="run it",
            code="print('result')",
        )
        mock_code.return_value = make_llm_response(program)

        review = Review(observation="Looks good", is_completed=True)
        mock_review.return_value = make_llm_response(review)

        csv_data = b"a,b\n1,2"
        run_single_task(
            task_index=0,
            task_hypothesis="Test hypothesis",
            data_info="test data info",
            user_goal="test",
            csv_bytes=csv_data,
            model="gpt-4o-mini-2024-07-18",
            progress_queue=progress_queue,
            sandbox=mock_sandbox,
            n_trial=3,
        )

        messages = []
        while not progress_queue.empty():
            messages.append(progress_queue.get_nowait())

        types = [m[0] for m in messages]
        assert "task_complete" in types

        task_msg = next(m for m in messages if m[0] == "task_complete")
        dt = task_msg[1]["data_thread"]
        assert dt.is_completed is True

    @patch("src.web.pipeline.generate_review")
    @patch("src.web.pipeline.generate_code")
    def test_task_retries_on_failure(
        self, mock_code: object, mock_review: object,
        progress_queue: queue.Queue,
        mock_sandbox: MockSandbox,
    ) -> None:
        program = Program(
            achievement_condition="done",
            execution_plan="run",
            code="x=1",
        )
        mock_code.return_value = make_llm_response(program)

        # First review: not complete; second: complete
        reviews = [
            make_llm_response(Review(observation="needs fix", is_completed=False)),
            make_llm_response(Review(observation="ok now", is_completed=True)),
        ]
        mock_review.side_effect = reviews

        run_single_task(
            task_index=0,
            task_hypothesis="H",
            data_info="data",
            user_goal="goal",
            csv_bytes=b"a\n1",
            model="gpt-4o-mini-2024-07-18",
            progress_queue=progress_queue,
            sandbox=mock_sandbox,
            n_trial=3,
        )

        # Should have called generate_code twice (initial + retry)
        assert mock_code.call_count == 2
        assert mock_review.call_count == 2


class TestRunReportGeneration:
    @patch("src.web.pipeline.generate_report")
    def test_report_with_appendix(
        self, mock_gen: object, progress_queue: queue.Queue,
        sample_plan: Plan, sample_data_thread: DataThread,
        tmp_path: object,
    ) -> None:
        mock_gen.return_value = make_llm_response("# Analysis Report\n\nResults here.")

        run_report_generation(
            data_info="data",
            user_goal="goal",
            task_results=[sample_data_thread],
            model="gpt-4o-mini-2024-07-18",
            output_dir=str(tmp_path),
            progress_queue=progress_queue,
            plan=sample_plan,
        )

        messages = []
        while not progress_queue.empty():
            messages.append(progress_queue.get_nowait())

        report_msg = next(m for m in messages if m[0] == "report_ready")
        report_text = report_msg[1]
        assert "# Analysis Report" in report_text
        assert "## Appendix: Analysis Code" in report_text
        assert sample_data_thread.code in report_text

    @patch("src.web.pipeline.generate_report")
    def test_report_without_plan(
        self, mock_gen: object, progress_queue: queue.Queue,
        sample_data_thread: DataThread, tmp_path: object,
    ) -> None:
        mock_gen.return_value = make_llm_response("# Report")

        run_report_generation(
            data_info="data",
            user_goal="goal",
            task_results=[sample_data_thread],
            model="gpt-4o-mini-2024-07-18",
            output_dir=str(tmp_path),
            progress_queue=progress_queue,
            plan=None,
        )

        messages = []
        while not progress_queue.empty():
            messages.append(progress_queue.get_nowait())

        report_msg = next(m for m in messages if m[0] == "report_ready")
        # Appendix should still be added (with fallback headings)
        assert "## Appendix: Analysis Code" in report_msg[1]
        assert "### Task 1" in report_msg[1]
