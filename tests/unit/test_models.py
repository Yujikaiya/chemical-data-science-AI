"""Unit tests for Pydantic data models."""

from __future__ import annotations

from src.models import DataThread, Plan, Program, Review, Task


class TestDataThread:
    def test_defaults(self) -> None:
        dt = DataThread(process_id="p1", thread_id=0, user_request="req")
        assert dt.code is None
        assert dt.is_completed is False
        assert dt.results == []
        assert dt.pathes == {}

    def test_full_construction(self, sample_data_thread: DataThread) -> None:
        assert sample_data_thread.process_id == "test-0"
        assert sample_data_thread.is_completed is True
        assert "describe" in (sample_data_thread.code or "")

    def test_serialization_roundtrip(self, sample_data_thread: DataThread) -> None:
        data = sample_data_thread.model_dump()
        restored = DataThread.model_validate(data)
        assert restored == sample_data_thread


class TestPlan:
    def test_plan_structure(self, sample_plan: Plan) -> None:
        assert len(sample_plan.tasks) == 2
        assert sample_plan.purpose != ""
        assert sample_plan.archivement != ""

    def test_task_fields(self, sample_task: Task) -> None:
        assert sample_task.hypothesis != ""
        assert sample_task.chart_type == "Bar chart"

    def test_plan_serialization(self, sample_plan: Plan) -> None:
        data = sample_plan.model_dump()
        restored = Plan.model_validate(data)
        assert len(restored.tasks) == len(sample_plan.tasks)
        assert restored.tasks[0].hypothesis == sample_plan.tasks[0].hypothesis


class TestProgram:
    def test_program_fields(self, sample_program: Program) -> None:
        assert "pandas" in sample_program.code
        assert sample_program.achievement_condition != ""
        assert sample_program.execution_plan != ""


class TestReview:
    def test_review_completed(self, sample_review: Review) -> None:
        assert sample_review.is_completed is True
        assert sample_review.observation != ""

    def test_review_not_completed(self) -> None:
        review = Review(observation="Error occurred", is_completed=False)
        assert review.is_completed is False
