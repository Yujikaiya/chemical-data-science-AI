"""Sidebar component: file upload, model selection, analysis request input."""

from __future__ import annotations

import io
import os

import pandas as pd
import streamlit as st

from src.llms.apis.openai import COST
from src.modules import describe_dataframe
from src.web.app_state import Phase, get_phase, reset_pipeline, set_phase


def render_sidebar() -> None:
    with st.sidebar:
        st.header("Data Analysis Agent")

        # --- CSV Upload ---
        uploaded = st.file_uploader("CSV file", type=["csv"])
        if uploaded is not None and uploaded != st.session_state.get("csv_file"):
            st.session_state.csv_file = uploaded
            csv_bytes = uploaded.getvalue()
            st.session_state.csv_bytes = csv_bytes
            file_obj = io.BytesIO(csv_bytes)
            st.session_state.data_info = describe_dataframe(file_object=file_obj)
            reset_pipeline()
            set_phase(Phase.IDLE)

        # --- Data preview ---
        if st.session_state.csv_bytes is not None:
            df = pd.read_csv(io.BytesIO(st.session_state.csv_bytes))
            st.dataframe(df.head(10), use_container_width=True)

        # --- Model selection ---
        model_names = list(COST.keys())
        current = st.session_state.selected_model
        idx = model_names.index(current) if current in model_names else 0
        st.session_state.selected_model = st.selectbox(
            "Model", model_names, index=idx
        )

        # --- Sandbox backend ---
        sandbox_options: dict[str, str] = {}
        if os.environ.get("E2B_API_KEY"):
            sandbox_options["E2B (Cloud)"] = "e2b"
        sandbox_options["Local (subprocess)"] = "local"

        current_backend = st.session_state.sandbox_backend
        # Fall back to first available option if current backend is unavailable
        current_label = next(
            (k for k, v in sandbox_options.items() if v == current_backend),
            next(iter(sandbox_options)),
        )
        labels = list(sandbox_options.keys())
        selected_label = st.selectbox(
            "Sandbox",
            labels,
            index=labels.index(current_label),
        )
        st.session_state.sandbox_backend = sandbox_options[selected_label]

        # --- Review steps (HITL) ---
        review_options = {"Plan": "plan", "Each Task": "task", "Report": "report"}
        current_review = st.session_state.review_steps
        current_labels = [
            k for k, v in review_options.items() if v in current_review
        ]
        selected_reviews = st.multiselect(
            "Review steps (human-in-the-loop)",
            options=list(review_options.keys()),
            default=current_labels,
            help="Select which steps require manual review. Unselected steps run automatically.",
        )
        st.session_state.review_steps = [
            review_options[label] for label in selected_reviews
        ]

        # --- Analysis request ---
        st.session_state.user_goal = st.text_area(
            "Analysis request",
            value=st.session_state.user_goal,
            placeholder="e.g. Conduct chemical analysis based on data to identify key factors for improving yield.",
        )

        # --- Start button ---
        phase = get_phase()
        can_start = (
            st.session_state.data_info is not None
            and st.session_state.user_goal.strip()
            and phase == Phase.IDLE
        )
        if st.button("Start Analysis", disabled=not can_start, use_container_width=True):
            reset_pipeline()
            set_phase(Phase.PLANNING)
            st.rerun()

        # --- Cost display ---
        if st.session_state.total_cost > 0:
            st.metric("Total Cost", f"${st.session_state.total_cost:.4f}")
