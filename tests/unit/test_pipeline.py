"""Unit tests for pipeline helpers (pipeline.py)."""

from __future__ import annotations

from src.models import DataThread, Plan, Task
from src.web.pipeline import _build_code_appendix


class TestBuildCodeAppendix:
    def test_empty_results(self) -> None:
        assert _build_code_appendix([], None) == ""

    def test_no_code_in_threads(self) -> None:
        dt = DataThread(
            process_id="p", thread_id=0, user_request="req", code=None
        )
        assert _build_code_appendix([dt], None) == ""

    def test_single_task_without_plan(self) -> None:
        dt = DataThread(
            process_id="p", thread_id=0, user_request="req",
            code="print('hello')",
        )
        result = _build_code_appendix([dt], None)
        assert "## Appendix: Analysis Code" in result
        assert "### Task 1" in result
        assert "```python" in result
        assert "print('hello')" in result

    def test_single_task_with_plan(self, sample_plan: Plan) -> None:
        dt = DataThread(
            process_id="p", thread_id=0, user_request="req",
            code="print('analysis')",
        )
        result = _build_code_appendix([dt], sample_plan)
        assert "## Appendix: Analysis Code" in result
        assert sample_plan.tasks[0].hypothesis in result

    def test_multiple_tasks(self, sample_plan: Plan) -> None:
        threads = [
            DataThread(
                process_id="p", thread_id=i, user_request="req",
                code=f"# task {i}",
            )
            for i in range(2)
        ]
        result = _build_code_appendix(threads, sample_plan)
        assert "### Task 1:" in result
        assert "### Task 2:" in result
        assert "# task 0" in result
        assert "# task 1" in result

    def test_skips_tasks_without_code(self, sample_plan: Plan) -> None:
        threads = [
            DataThread(
                process_id="p", thread_id=0, user_request="req",
                code="print('x')",
            ),
            DataThread(
                process_id="p", thread_id=1, user_request="req",
                code=None,
            ),
        ]
        result = _build_code_appendix(threads, sample_plan)
        assert "### Task 1:" in result
        assert "### Task 2:" not in result

    def test_appendix_starts_with_separator(self) -> None:
        dt = DataThread(
            process_id="p", thread_id=0, user_request="req", code="x=1"
        )
        result = _build_code_appendix([dt], None)
        assert result.startswith("\n\n---\n")
