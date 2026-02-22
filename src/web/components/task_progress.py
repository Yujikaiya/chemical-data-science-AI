"""Task execution display: code, results, images, review + approval gate."""

from __future__ import annotations

import base64

import streamlit as st

from src.models import DataThread
from src.web.app_state import Phase, set_phase


def render_task_results(task_results: list[DataThread], plan_tasks: list) -> None:
    """Render completed task results as expandable sections (no buttons)."""
    for i, dt in enumerate(task_results):
        task_label = plan_tasks[i].hypothesis[:80] if i < len(plan_tasks) else f"Task {i + 1}"
        with st.expander(f"Task {i + 1}: {task_label}", expanded=(i == len(task_results) - 1)):
            _render_single_result(dt)


def render_all_tasks_done(task_results: list[DataThread], plan_tasks: list) -> None:
    """Show all task results + Generate Report button (only when truly all done)."""
    st.subheader("All Tasks Completed")
    render_task_results(task_results, plan_tasks)
    st.divider()
    st.success(f"All {len(plan_tasks)} tasks completed!")
    if st.button("Generate Report", use_container_width=True, type="primary"):
        set_phase(Phase.REPORTING)
        st.rerun()


def render_task_review_gate(task_index: int, data_thread: DataThread, plan_tasks: list) -> None:
    """Show the latest completed task with approve/retry options."""
    total = len(plan_tasks)
    is_last = task_index + 1 >= total
    task_label = plan_tasks[task_index].hypothesis[:80] if task_index < total else f"Task {task_index + 1}"

    st.subheader(f"Review: Task {task_index + 1} / {total}")
    st.caption(task_label)
    _render_single_result(data_thread)

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        btn_label = "Approve & Generate Report" if is_last else "Approve & Next"
        if st.button(btn_label, use_container_width=True, type="primary"):
            next_idx = task_index + 1
            st.session_state.current_task_index = next_idx
            st.session_state.task_feedback = None
            if is_last:
                set_phase(Phase.REPORTING)
            else:
                set_phase(Phase.EXECUTING)
            st.rerun()
    with col2:
        feedback = st.text_area(
            "Feedback for re-execution",
            key=f"task_feedback_{task_index}",
            placeholder="e.g. Use a different chart type...",
        )
        if st.button("Re-execute with Feedback", use_container_width=True):
            if st.session_state.task_results:
                st.session_state.task_results.pop()
            st.session_state.task_feedback = feedback if feedback.strip() else None
            set_phase(Phase.EXECUTING)
            st.rerun()


def _render_single_result(dt: DataThread) -> None:
    """Render a single DataThread result."""
    if dt.code:
        st.code(dt.code, language="python")
    if dt.stdout:
        st.text_area("stdout", dt.stdout, height=150, disabled=True)
    if dt.stderr:
        st.warning(f"stderr: {dt.stderr}")
    if dt.error:
        st.error(f"Error: {dt.error}")

    # Images
    for res in dt.results:
        if res.get("type") == "png" and res.get("content"):
            try:
                img_data = base64.b64decode(res["content"])
                st.image(img_data)
            except Exception:
                st.warning("Could not decode image")
        elif res.get("type") == "raw" and res.get("content"):
            st.text(res["content"])

    if dt.observation:
        st.info(f"Review: {dt.observation}")
    if dt.is_completed:
        st.success("Task completed successfully")
    else:
        st.warning("Task did not meet completion criteria")
