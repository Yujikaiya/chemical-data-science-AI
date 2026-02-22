"""Data Analysis Agent — Streamlit Web App."""

from __future__ import annotations

import os
import time

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from src.web.app_state import Phase, get_phase, init_state, set_phase
from src.web.components.plan_viewer import render_plan
from src.web.components.report_viewer import render_report
from src.web.components.sidebar import render_sidebar
from src.web.components.task_progress import (
    render_all_tasks_done,
    render_task_results,
    render_task_review_gate,
)
from src.web.pipeline import (
    run_plan_generation,
    run_report_generation,
    run_single_task,
    start_in_thread,
)

st.set_page_config(page_title="Data Analysis Agent", layout="wide")

OUTPUT_DIR = "outputs/web"

# --- Initialize ---
init_state()
render_sidebar()


# --- Drain progress queue ---
def drain_queue() -> None:
    """Drain all messages from the progress queue into session state."""
    q = st.session_state.progress_queue
    while not q.empty():
        try:
            msg_type, payload = q.get_nowait()
            if msg_type == "cost":
                st.session_state.total_cost += payload
            elif msg_type == "error":
                st.session_state.error = payload
            elif msg_type == "plan_ready":
                st.session_state.plan = payload
                set_phase(Phase.PLAN_READY)
            elif msg_type == "task_complete":
                dt = payload["data_thread"]
                st.session_state.task_results.append(dt)
                set_phase(Phase.TASKS_COMPLETE)
            elif msg_type == "report_ready":
                st.session_state.report = payload
                set_phase(Phase.REPORT_READY)
            else:
                st.session_state.progress_messages.append((msg_type, payload))
        except Exception:
            break


# --- Create sandbox helper ---
def _create_sandbox():
    """Create a new sandbox for a task (fresh per task to avoid timeouts)."""
    from src.sandbox import create_sandbox
    return create_sandbox(backend=st.session_state.sandbox_backend)


def _wait_for_thread(thread) -> None:
    """Wait for a background thread, polling the queue periodically."""
    while thread.is_alive():
        drain_queue()
        time.sleep(0.5)
    drain_queue()


def _render_progress(container, render_details: bool = False) -> None:
    """Render progress messages inside a container. Only shows the latest
    status (overwriting previous) and appends detail messages once."""
    msgs = st.session_state.progress_messages

    # Find latest status
    latest_status = None
    for msg_type, payload in msgs:
        if msg_type == "status":
            latest_status = payload

    if latest_status:
        container.write(f"**{latest_status}**")

    if not render_details:
        return

    for msg_type, payload in msgs:
        if msg_type == "code":
            container.code(payload["code"], language="python")
        elif msg_type == "execution":
            if payload.get("stdout"):
                container.text(payload["stdout"][:500])
            if payload.get("stderr"):
                container.warning(payload["stderr"][:500])
        elif msg_type == "review":
            attempt = payload.get("attempt", "?")
            max_a = payload.get("max_attempts", "?")
            container.info(
                f"Review (attempt {attempt}/{max_a}): "
                f"{payload.get('observation', '')[:200]}"
            )


# --- Phase: IDLE ---
phase = get_phase()

if phase == Phase.IDLE:
    st.title("Data Analysis Agent")
    st.info("Upload a CSV file and enter your analysis request in the sidebar to get started.")

# --- Phase: PLANNING ---
elif phase == Phase.PLANNING:
    st.title("Generating Plan...")
    if "planning_thread" not in st.session_state or st.session_state.planning_thread is None or not st.session_state.planning_thread.is_alive():
        st.session_state.planning_thread = start_in_thread(
            run_plan_generation,
            data_info=st.session_state.data_info,
            user_goal=st.session_state.user_goal,
            model=st.session_state.selected_model,
            progress_queue=st.session_state.progress_queue,
            feedback=st.session_state.plan_feedback,
        )
    with st.spinner("Generating analysis plan..."):
        _wait_for_thread(st.session_state.planning_thread)
    st.session_state.planning_thread = None
    st.session_state.progress_messages = []
    if st.session_state.error:
        st.error(st.session_state.error)
    elif get_phase() == Phase.PLAN_READY:
        st.rerun()

# --- Phase: PLAN_READY ---
elif phase == Phase.PLAN_READY:
    if st.session_state.plan is not None:
        if "plan" not in st.session_state.review_steps:
            # Auto-approve: skip plan review
            st.session_state.current_task_index = 0
            st.session_state.task_results = []
            set_phase(Phase.EXECUTING)
            st.rerun()
        else:
            render_plan(st.session_state.plan)
    else:
        st.warning("No plan available.")
        set_phase(Phase.IDLE)
        st.rerun()

# --- Phase: EXECUTING ---
elif phase == Phase.EXECUTING:
    plan = st.session_state.plan
    task_index = st.session_state.current_task_index

    if plan is None or task_index >= len(plan.tasks):
        set_phase(Phase.TASKS_COMPLETE)
        st.rerun()
    else:
        task = plan.tasks[task_index]
        st.title(f"Executing Task {task_index + 1} / {len(plan.tasks)}")

        # Show previously completed tasks
        if st.session_state.task_results:
            render_task_results(st.session_state.task_results, plan.tasks)
            st.divider()

        if "executing_thread" not in st.session_state or st.session_state.executing_thread is None or not st.session_state.executing_thread.is_alive():
            sandbox = _create_sandbox()
            st.session_state.current_sandbox = sandbox
            st.session_state.executing_thread = start_in_thread(
                run_single_task,
                task_index=task_index,
                task_hypothesis=task.hypothesis,
                data_info=st.session_state.data_info,
                user_goal=st.session_state.user_goal,
                csv_bytes=st.session_state.csv_bytes,
                model=st.session_state.selected_model,
                progress_queue=st.session_state.progress_queue,
                sandbox=sandbox,
                feedback=st.session_state.task_feedback,
                sandbox_backend=st.session_state.sandbox_backend,
            )

        with st.status(f"Executing Task {task_index + 1}...", expanded=True) as status:
            _wait_for_thread(st.session_state.executing_thread)
            _render_progress(status, render_details=True)
            if st.session_state.error:
                status.update(label="Error", state="error")
                st.error(st.session_state.error)
            else:
                status.update(label="Task complete!", state="complete")

        st.session_state.executing_thread = None
        st.session_state.progress_messages = []
        # Close sandbox after task completes
        if hasattr(st.session_state, "current_sandbox") and st.session_state.current_sandbox is not None:
            try:
                st.session_state.current_sandbox.close()
            except Exception:
                pass
            st.session_state.current_sandbox = None

        # Show review gate
        if get_phase() == Phase.TASKS_COMPLETE and st.session_state.task_results:
            st.rerun()

# --- Phase: TASKS_COMPLETE ---
elif phase == Phase.TASKS_COMPLETE:
    plan = st.session_state.plan
    if plan and st.session_state.task_results:
        all_done = len(st.session_state.task_results) >= len(plan.tasks)

        if "task" not in st.session_state.review_steps:
            # Auto-advance: skip task review
            if all_done:
                set_phase(Phase.REPORTING)
            else:
                st.session_state.current_task_index = len(st.session_state.task_results)
                st.session_state.task_feedback = None
                set_phase(Phase.EXECUTING)
            st.rerun()
        elif all_done:
            # All tasks truly finished — show summary + Generate Report
            render_all_tasks_done(st.session_state.task_results, plan.tasks)
        else:
            # Single task just finished — show review gate
            last_result = st.session_state.task_results[-1]
            last_index = len(st.session_state.task_results) - 1

            # Show previously completed tasks
            if len(st.session_state.task_results) > 1:
                st.subheader("Completed Tasks")
                render_task_results(st.session_state.task_results[:-1], plan.tasks)
                st.divider()

            render_task_review_gate(last_index, last_result, plan.tasks)
    else:
        st.warning("No task results available.")
        set_phase(Phase.IDLE)
        st.rerun()

# --- Phase: REPORTING ---
elif phase == Phase.REPORTING:
    st.title("Generating Report...")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if "reporting_thread" not in st.session_state or st.session_state.reporting_thread is None or not st.session_state.reporting_thread.is_alive():
        st.session_state.reporting_thread = start_in_thread(
            run_report_generation,
            data_info=st.session_state.data_info,
            user_goal=st.session_state.user_goal,
            task_results=list(st.session_state.task_results),
            model=st.session_state.selected_model,
            output_dir=OUTPUT_DIR,
            progress_queue=st.session_state.progress_queue,
            feedback=st.session_state.report_feedback,
            plan=st.session_state.plan,
        )

    with st.spinner("Generating report..."):
        _wait_for_thread(st.session_state.reporting_thread)
    st.session_state.reporting_thread = None
    st.session_state.progress_messages = []
    if st.session_state.error:
        st.error(st.session_state.error)
    elif get_phase() == Phase.REPORT_READY:
        st.rerun()

# --- Phase: REPORT_READY ---
elif phase == Phase.REPORT_READY:
    review_steps = st.session_state.review_steps
    if st.session_state.report is not None:
        render_report(
            st.session_state.report,
            output_dir=OUTPUT_DIR,
            show_feedback="report" in review_steps,
        )
    else:
        st.warning("No report available.")
        set_phase(Phase.IDLE)
        st.rerun()
