"""Unit tests for session state management (app_state.py)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from src.web.app_state import Phase, _DEFAULTS


class TestPhase:
    def test_all_phases_exist(self) -> None:
        expected = {
            "IDLE", "PLANNING", "PLAN_READY", "EXECUTING",
            "TASKS_COMPLETE", "REPORTING", "REPORT_READY",
        }
        assert {p.name for p in Phase} == expected

    def test_phase_values_are_strings(self) -> None:
        for phase in Phase:
            assert isinstance(phase.value, str)


class TestDefaults:
    def test_review_steps_default(self) -> None:
        assert "review_steps" in _DEFAULTS
        assert _DEFAULTS["review_steps"] == ["plan", "task", "report"]

    def test_default_phase_is_idle(self) -> None:
        assert _DEFAULTS["phase"] == Phase.IDLE

    def test_default_model(self) -> None:
        assert _DEFAULTS["selected_model"] == "gpt-4o-mini-2024-07-18"

    def test_default_sandbox_backend(self) -> None:
        assert _DEFAULTS["sandbox_backend"] == "e2b"


class TestInitState:
    def test_list_defaults_are_copied_not_shared(self) -> None:
        """Ensure list defaults (like review_steps) get their default values,
        not empty lists."""
        mock_session = {}

        with patch("src.web.app_state.st") as mock_st:
            mock_st.session_state = mock_session
            from src.web.app_state import init_state
            init_state()

        # review_steps should be ["plan", "task", "report"], not []
        assert mock_session["review_steps"] == ["plan", "task", "report"]
        # task_results should be [] (its default)
        assert mock_session["task_results"] == []

    def test_init_state_is_idempotent(self) -> None:
        """Calling init_state twice should not overwrite existing values."""
        mock_session: dict = {}

        with patch("src.web.app_state.st") as mock_st:
            mock_st.session_state = mock_session
            from src.web.app_state import init_state
            init_state()
            # Modify a value
            mock_session["review_steps"] = ["plan"]
            # Re-init
            init_state()
            # Should keep the modified value
            assert mock_session["review_steps"] == ["plan"]
