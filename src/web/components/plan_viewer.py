"""Plan viewer component: display plan, approve/reject/feedback."""

from __future__ import annotations

import streamlit as st

from src.models import Plan
from src.web.app_state import Phase, set_phase


def render_plan(plan: Plan) -> None:
    st.subheader("Analysis Plan")
    st.markdown(f"**Purpose:** {plan.purpose}")
    st.markdown(f"**Achievement criteria:** {plan.archivement}")

    for i, task in enumerate(plan.tasks):
        with st.expander(f"Task {i + 1}: {task.hypothesis[:80]}", expanded=False):
            st.markdown(f"**Hypothesis:** {task.hypothesis}")
            st.markdown(f"**Purpose:** {task.purpose}")
            st.markdown(f"**Description:** {task.description}")
            st.markdown(f"**Chart type:** {task.chart_type}")

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Approve Plan", use_container_width=True, type="primary"):
            st.session_state.current_task_index = 0
            st.session_state.task_results = []
            set_phase(Phase.EXECUTING)
            st.rerun()
    with col2:
        if st.button("Regenerate Plan", use_container_width=True):
            st.session_state.plan = None
            st.session_state.plan_feedback = None
            set_phase(Phase.PLANNING)
            st.rerun()

    # Feedback-based regeneration
    feedback = st.text_area(
        "Feedback for plan regeneration (optional)",
        key="plan_feedback_input",
        placeholder="e.g. Add a task for correlation analysis...",
    )
    if st.button("Regenerate with Feedback"):
        st.session_state.plan = None
        st.session_state.plan_feedback = feedback if feedback.strip() else None
        set_phase(Phase.PLANNING)
        st.rerun()
