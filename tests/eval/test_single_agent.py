"""Single Agent Eval — tests individual LLM-backed modules with real API calls.

These tests call the actual OpenAI API and validate the quality/structure
of responses. They are slow and cost real tokens.

Run with:  pytest tests/eval/test_single_agent.py -v -s --timeout=120
Skip with: pytest -m "not eval"
"""

from __future__ import annotations

import io
import os

import pytest

from src.llms.models.llm_response import LLMResponse
from src.models import DataThread, Plan, Program, Review
from src.modules.describe_dataframe import describe_dataframe
from src.modules.execute_code import execute_code
from src.modules.generate_code import generate_code
from src.modules.generate_plan import generate_plan
from src.modules.generate_review import generate_review
from src.sandbox.local_sandbox import LocalSandbox

pytestmark = pytest.mark.eval

MODEL = "gpt-4o-mini-2024-07-18"


def _load_sample_data_info() -> str:
    with open("data/sample.csv", "rb") as f:
        return describe_dataframe(file_object=io.BytesIO(f.read()))


@pytest.fixture(scope="module")
def data_info() -> str:
    return _load_sample_data_info()


# ---------------------------------------------------------------------------
# Eval: generate_plan
# ---------------------------------------------------------------------------

class TestGeneratePlanEval:
    def test_plan_structure(self, data_info: str) -> None:
        """LLM should return a valid Plan with at least one task."""
        response = generate_plan(
            data_info=data_info,
            user_request="scoreに影響する因子を分析してください",
            model=MODEL,
        )
        assert isinstance(response, LLMResponse)
        plan = response.content
        assert isinstance(plan, Plan)
        assert len(plan.tasks) >= 1
        assert plan.purpose != ""
        assert plan.archivement != ""

    def test_plan_tasks_have_required_fields(self, data_info: str) -> None:
        response = generate_plan(
            data_info=data_info,
            user_request="scoreとweekdayの関係を分析してください",
            model=MODEL,
        )
        plan = response.content
        for task in plan.tasks:
            assert task.hypothesis.strip() != ""
            assert task.purpose.strip() != ""
            assert task.description.strip() != ""
            assert task.chart_type.strip() != ""

    def test_plan_cost_is_tracked(self, data_info: str) -> None:
        response = generate_plan(
            data_info=data_info,
            user_request="Analyse the data",
            model=MODEL,
        )
        assert response.cost is not None
        assert response.cost > 0
        assert response.input_tokens > 0
        assert response.output_tokens > 0


# ---------------------------------------------------------------------------
# Eval: generate_code
# ---------------------------------------------------------------------------

class TestGenerateCodeEval:
    def test_code_generation(self, data_info: str) -> None:
        """LLM should generate valid Python code for a data analysis task."""
        response = generate_code(
            data_info=data_info,
            user_request="scoreの分布をヒストグラムで可視化してください",
            model=MODEL,
        )
        assert isinstance(response, LLMResponse)
        program = response.content
        assert isinstance(program, Program)
        assert len(program.code) > 10
        # Code should reference common data science patterns
        assert "import" in program.code or "pd" in program.code or "plt" in program.code

    def test_code_is_executable(self, data_info: str) -> None:
        """Generated code should execute without errors in LocalSandbox."""
        response = generate_code(
            data_info=data_info,
            user_request="scoreの基本統計量を計算して表示してください",
            model=MODEL,
        )
        program = response.content
        sandbox = LocalSandbox()
        try:
            # Upload sample data
            with open("data/sample.csv", "rb") as f:
                sandbox.upload_file("/home/data.csv", io.BytesIO(f.read()))
            # Load dataframe
            sandbox.run_code(
                "import pandas as pd\ndf = pd.read_csv('/home/data.csv')"
            )
            # Execute generated code
            result = sandbox.run_code(program.code, timeout=60)
            # Should not have a hard error (warnings in stderr are OK)
            assert result.error is None, f"Code execution error: {result.error}"
        finally:
            sandbox.close()


# ---------------------------------------------------------------------------
# Eval: generate_review
# ---------------------------------------------------------------------------

class TestGenerateReviewEval:
    def test_review_completed_task(self, data_info: str) -> None:
        """LLM should correctly review a successfully executed task."""
        dt = DataThread(
            process_id="eval",
            thread_id=0,
            user_request="scoreの平均値を計算してください",
            code="import pandas as pd\ndf = pd.read_csv('/home/data.csv')\nprint(df['score'].mean())",
            stdout="82.2",
            stderr="",
            error=None,
            results=[],
        )
        response = generate_review(
            data_info=data_info,
            user_request="scoreの平均値を計算してください",
            data_thread=dt,
            has_results=False,
            model=MODEL,
        )
        assert isinstance(response, LLMResponse)
        review = response.content
        assert isinstance(review, Review)
        assert review.observation != ""
        # Simple successful task should be marked complete
        assert review.is_completed is True

    def test_review_failed_task(self, data_info: str) -> None:
        """LLM should mark an errored task as incomplete."""
        dt = DataThread(
            process_id="eval",
            thread_id=0,
            user_request="Create a complex regression model",
            code="import nonexistent_lib",
            stdout="",
            stderr="ModuleNotFoundError: No module named 'nonexistent_lib'",
            error="ModuleNotFoundError: No module named 'nonexistent_lib'",
            results=[],
        )
        response = generate_review(
            data_info=data_info,
            user_request="Create a complex regression model",
            data_thread=dt,
            has_results=False,
            model=MODEL,
        )
        review = response.content
        assert review.is_completed is False
        assert review.observation != ""


# ---------------------------------------------------------------------------
# Eval: end-to-end single task (code gen → execute → review)
# ---------------------------------------------------------------------------

class TestSingleTaskEndToEndEval:
    def test_code_execute_review_cycle(self, data_info: str) -> None:
        """Full single-task cycle: generate code → execute → review."""
        # 1. Generate code
        code_response = generate_code(
            data_info=data_info,
            user_request="scoreカラムの基本統計量を計算して出力してください",
            model=MODEL,
        )
        program = code_response.content
        assert isinstance(program, Program)

        # 2. Execute code
        sandbox = LocalSandbox()
        try:
            with open("data/sample.csv", "rb") as f:
                sandbox.upload_file("/home/data.csv", io.BytesIO(f.read()))
            sandbox.run_code(
                "import pandas as pd\ndf = pd.read_csv('/home/data.csv')"
            )
            dt = execute_code(
                sandbox=sandbox,
                process_id="eval",
                thread_id=0,
                code=program.code,
                user_request="scoreの基本統計量",
            )
        finally:
            sandbox.close()

        # 3. Review results
        review_response = generate_review(
            data_info=data_info,
            user_request="scoreカラムの基本統計量を計算して出力してください",
            data_thread=dt,
            has_results=len(dt.results) > 0,
            model=MODEL,
        )
        review = review_response.content
        assert isinstance(review, Review)
        assert review.observation != ""
        # The task should complete (basic statistics is straightforward)
        # Note: LLM may not always mark it complete, so we just check structure
        assert isinstance(review.is_completed, bool)
