"""Pipeline orchestrator — calls existing modules, posts progress to queue."""

from __future__ import annotations

import io
import queue
import threading
from typing import TYPE_CHECKING

from loguru import logger

from src.models import DataThread, Plan
from src.modules import (
    describe_dataframe,
    execute_code,
    generate_code,
    generate_plan,
    generate_report,
    generate_review,
    set_dataframe,
)

if TYPE_CHECKING:
    from src.sandbox.interface import SandboxInterface


def _post(q: queue.Queue, msg_type: str, payload: object) -> None:
    q.put((msg_type, payload))


def run_plan_generation(
    data_info: str,
    user_goal: str,
    model: str,
    progress_queue: queue.Queue,
    feedback: str | None = None,
) -> None:
    """Generate an analysis plan (runs in background thread)."""
    try:
        _post(progress_queue, "status", "Generating analysis plan...")
        request = user_goal
        if feedback:
            request += f"\n\nUser feedback on previous plan: {feedback}"
        response = generate_plan(
            data_info=data_info,
            user_request=request,
            model=model,
        )
        plan: Plan = response.content
        _post(progress_queue, "cost", response.cost or 0.0)
        _post(progress_queue, "plan_ready", plan)
    except Exception as e:
        logger.exception("Plan generation failed")
        _post(progress_queue, "error", str(e))


def run_single_task(
    task_index: int,
    task_hypothesis: str,
    data_info: str,
    user_goal: str,
    csv_bytes: bytes,
    model: str,
    progress_queue: queue.Queue,
    sandbox: SandboxInterface,
    feedback: str | None = None,
    n_trial: int = 3,
    sandbox_backend: str = "e2b",
) -> None:
    """Execute a single analysis task (runs in background thread)."""
    try:
        process_id = f"web-{task_index}"
        user_request = task_hypothesis
        if feedback:
            user_request += f"\n\nUser feedback: {feedback}"

        _post(progress_queue, "status", f"Task {task_index + 1}: Uploading data...")
        file_obj = io.BytesIO(csv_bytes)
        set_dataframe(sandbox=sandbox, file_object=file_obj)

        # Create a save directory for this task inside the sandbox
        remote_save_dir = f"outputs/{process_id}"
        sandbox.run_code(
            f"import os; os.makedirs('{remote_save_dir}', exist_ok=True)"
        )

        data_threads: list[DataThread] = []
        for thread_id in range(n_trial):
            # Code generation
            _post(
                progress_queue,
                "status",
                f"Task {task_index + 1}: Generating code (attempt {thread_id + 1}/{n_trial})...",
            )
            previous_thread = data_threads[-1] if data_threads else None
            response = generate_code(
                data_info=data_info,
                user_request=user_request,
                remote_save_dir=remote_save_dir,
                previous_thread=previous_thread,
                model=model,
                sandbox_backend=sandbox_backend,
            )
            program = response.content
            _post(progress_queue, "cost", response.cost or 0.0)
            _post(
                progress_queue,
                "code",
                {"task_index": task_index, "code": program.code},
            )

            # Code execution
            _post(
                progress_queue,
                "status",
                f"Task {task_index + 1}: Executing code (attempt {thread_id + 1}/{n_trial})...",
            )
            data_thread = execute_code(
                sandbox,
                process_id=process_id,
                thread_id=thread_id,
                code=program.code,
                user_request=user_request,
            )
            _post(
                progress_queue,
                "execution",
                {
                    "task_index": task_index,
                    "stdout": data_thread.stdout,
                    "stderr": data_thread.stderr,
                    "error": data_thread.error,
                    "results": data_thread.results,
                },
            )

            # Review
            _post(
                progress_queue,
                "status",
                f"Task {task_index + 1}: Reviewing results (attempt {thread_id + 1}/{n_trial})...",
            )
            has_results = len(data_thread.results) > 0
            response = generate_review(
                user_request=user_request,
                data_info=data_info,
                data_thread=data_thread,
                has_results=has_results,
                remote_save_dir=remote_save_dir,
                model=model,
            )
            review = response.content
            _post(progress_queue, "cost", response.cost or 0.0)
            data_thread.observation = review.observation
            data_thread.is_completed = review.is_completed
            data_threads.append(data_thread)

            _post(
                progress_queue,
                "review",
                {
                    "task_index": task_index,
                    "observation": review.observation,
                    "is_completed": review.is_completed,
                    "attempt": thread_id + 1,
                    "max_attempts": n_trial,
                },
            )

            if data_thread.is_completed:
                logger.success(
                    f"Task {task_index + 1} completed on attempt {thread_id + 1}"
                )
                break

            logger.warning(
                f"Task {task_index + 1} attempt {thread_id + 1} not completed: "
                f"{review.observation[:100]}"
            )

        _post(
            progress_queue,
            "task_complete",
            {"task_index": task_index, "data_thread": data_threads[-1]},
        )
    except Exception as e:
        logger.exception(f"Task {task_index} failed")
        _post(progress_queue, "error", f"Task {task_index + 1} failed: {e}")


def run_report_generation(
    data_info: str,
    user_goal: str,
    task_results: list[DataThread],
    model: str,
    output_dir: str,
    progress_queue: queue.Queue,
    feedback: str | None = None,
    plan: Plan | None = None,
) -> None:
    """Generate the final report (runs in background thread)."""
    try:
        _post(progress_queue, "status", "Generating report...")
        request = user_goal
        if feedback:
            request += f"\n\nUser feedback on previous report: {feedback}"
        response = generate_report(
            data_info=data_info,
            user_request=request,
            process_data_threads=task_results,
            model=model,
            output_dir=output_dir,
        )
        _post(progress_queue, "cost", response.cost or 0.0)

        report_text: str = response.content
        # Append analysis code as Appendix
        appendix = _build_code_appendix(task_results, plan)
        if appendix:
            report_text = report_text + appendix

        _post(progress_queue, "report_ready", report_text)
    except Exception as e:
        logger.exception("Report generation failed")
        _post(progress_queue, "error", str(e))


def _build_code_appendix(
    task_results: list[DataThread], plan: Plan | None
) -> str:
    """Build a markdown Appendix section with analysis code from each task."""
    sections: list[str] = []
    for i, dt in enumerate(task_results):
        if not dt.code:
            continue
        if plan and i < len(plan.tasks):
            heading = f"### Task {i + 1}: {plan.tasks[i].hypothesis}"
        else:
            heading = f"### Task {i + 1}"
        sections.append(f"{heading}\n\n```python\n{dt.code}\n```")
    if not sections:
        return ""
    return "\n\n---\n\n## Appendix: Analysis Code\n\n" + "\n\n".join(sections) + "\n"


def start_in_thread(target, **kwargs) -> threading.Thread:
    """Run a pipeline function in a daemon thread."""
    t = threading.Thread(target=target, kwargs=kwargs, daemon=True)
    t.start()
    return t
