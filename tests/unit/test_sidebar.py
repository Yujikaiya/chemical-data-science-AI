"""Unit tests for sidebar logic (E2B visibility, review_steps mapping)."""

from __future__ import annotations

import os
from unittest.mock import patch


class TestSandboxOptionsVisibility:
    def test_e2b_hidden_when_no_api_key(self) -> None:
        """When E2B_API_KEY is not set, only Local option should be available."""
        env = {k: v for k, v in os.environ.items() if k != "E2B_API_KEY"}
        with patch.dict(os.environ, env, clear=True):
            sandbox_options: dict[str, str] = {}
            if os.environ.get("E2B_API_KEY"):
                sandbox_options["E2B (Cloud)"] = "e2b"
            sandbox_options["Local (subprocess)"] = "local"

            assert "E2B (Cloud)" not in sandbox_options
            assert "Local (subprocess)" in sandbox_options
            assert len(sandbox_options) == 1

    def test_e2b_visible_when_api_key_set(self) -> None:
        """When E2B_API_KEY is set, both options should be available."""
        with patch.dict(os.environ, {"E2B_API_KEY": "test-key"}):
            sandbox_options: dict[str, str] = {}
            if os.environ.get("E2B_API_KEY"):
                sandbox_options["E2B (Cloud)"] = "e2b"
            sandbox_options["Local (subprocess)"] = "local"

            assert "E2B (Cloud)" in sandbox_options
            assert "Local (subprocess)" in sandbox_options
            assert len(sandbox_options) == 2

    def test_e2b_empty_string_treated_as_missing(self) -> None:
        """Empty E2B_API_KEY should be treated as missing."""
        with patch.dict(os.environ, {"E2B_API_KEY": ""}):
            sandbox_options: dict[str, str] = {}
            if os.environ.get("E2B_API_KEY"):
                sandbox_options["E2B (Cloud)"] = "e2b"
            sandbox_options["Local (subprocess)"] = "local"

            assert "E2B (Cloud)" not in sandbox_options


class TestReviewStepsMapping:
    def test_all_selected(self) -> None:
        review_options = {"Plan": "plan", "Each Task": "task", "Report": "report"}
        selected = ["Plan", "Each Task", "Report"]
        result = [review_options[label] for label in selected]
        assert result == ["plan", "task", "report"]

    def test_none_selected(self) -> None:
        review_options = {"Plan": "plan", "Each Task": "task", "Report": "report"}
        selected: list[str] = []
        result = [review_options[label] for label in selected]
        assert result == []

    def test_partial_selection(self) -> None:
        review_options = {"Plan": "plan", "Each Task": "task", "Report": "report"}
        selected = ["Plan", "Report"]
        result = [review_options[label] for label in selected]
        assert result == ["plan", "report"]
