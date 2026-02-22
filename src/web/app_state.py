"""Session state management for the Streamlit web app."""

from __future__ import annotations

import queue
from enum import Enum
from typing import Any

import streamlit as st

from src.models import DataThread, Plan


class Phase(str, Enum):
    IDLE = "idle"
    PLANNING = "planning"
    PLAN_READY = "plan_ready"
    EXECUTING = "executing"
    TASKS_COMPLETE = "tasks_complete"
    REPORTING = "reporting"
    REPORT_READY = "report_ready"


# All session state keys with defaults
_DEFAULTS: dict[str, Any] = {
    "phase": Phase.IDLE,
    "csv_file": None,
    "csv_bytes": None,
    "data_info": None,
    "user_goal": "",
    "selected_model": "gpt-4o-mini-2024-07-18",
    "sandbox_backend": "e2b",
    "plan": None,
    "plan_feedback": None,
    "task_results": [],
    "current_task_index": 0,
    "task_feedback": None,
    "report": None,
    "report_feedback": None,
    "review_steps": ["plan", "task", "report"],
    "progress_queue": None,
    "progress_messages": [],
    "error": None,
    "total_cost": 0.0,
}


def init_state() -> None:
    """Initialize session state with defaults (idempotent)."""
    # Build a dict of missing keys first to avoid mutating session_state
    # while Streamlit is iterating over it internally.
    to_set: dict[str, Any] = {}
    for key, default in _DEFAULTS.items():
        if key not in st.session_state:
            if key == "progress_queue":
                to_set[key] = queue.Queue()
            elif isinstance(default, list):
                to_set[key] = list(default)
            else:
                to_set[key] = default
    for key, value in to_set.items():
        st.session_state[key] = value


def set_phase(phase: Phase) -> None:
    st.session_state.phase = phase


def get_phase() -> Phase:
    return st.session_state.phase


def reset_pipeline() -> None:
    """Reset pipeline state for a new run, keeping CSV and model selection."""
    st.session_state.plan = None
    st.session_state.plan_feedback = None
    st.session_state.task_results = []
    st.session_state.current_task_index = 0
    st.session_state.task_feedback = None
    st.session_state.report = None
    st.session_state.report_feedback = None
    st.session_state.progress_queue = queue.Queue()
    st.session_state.progress_messages = []
    st.session_state.error = None
    st.session_state.total_cost = 0.0
