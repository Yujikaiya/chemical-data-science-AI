"""Report viewer: display markdown report with images, download, feedback."""

from __future__ import annotations

import io
import os
import re
import zipfile

import streamlit as st

from src.web.app_state import Phase, set_phase


def render_report(
    report: str, output_dir: str = "outputs/web", show_feedback: bool = True
) -> None:
    st.subheader("Analysis Report")

    # Split report on image references and render with inline images
    _render_markdown_with_images(report, output_dir)

    st.divider()

    # Download buttons
    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button(
            "Download Report (Markdown)",
            data=report,
            file_name="report.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with col_dl2:
        zip_bytes = _create_zip(report, output_dir)
        st.download_button(
            "Download Report (ZIP with images)",
            data=zip_bytes,
            file_name="report.zip",
            mime="application/zip",
            use_container_width=True,
        )

    if show_feedback:
        # Feedback-based regeneration
        st.divider()
        feedback = st.text_area(
            "Feedback for report regeneration",
            key="report_feedback_input",
            placeholder="e.g. Add more details about the correlation analysis...",
        )
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Regenerate with Feedback", use_container_width=True):
                st.session_state.report = None
                st.session_state.report_feedback = feedback if feedback.strip() else None
                set_phase(Phase.REPORTING)
                st.rerun()
        with col2:
            if st.button("New Analysis", use_container_width=True):
                set_phase(Phase.IDLE)
                st.rerun()
    else:
        st.divider()
        if st.button("New Analysis", use_container_width=True):
            set_phase(Phase.IDLE)
            st.rerun()


def _create_zip(report: str, output_dir: str) -> bytes:
    """Create an in-memory ZIP containing report.md and all PNG images."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("report.md", report)
        if os.path.isdir(output_dir):
            for fname in sorted(os.listdir(output_dir)):
                if fname.lower().endswith(".png"):
                    fpath = os.path.join(output_dir, fname)
                    zf.write(fpath, fname)
    return buf.getvalue()


def _render_markdown_with_images(report: str, output_dir: str) -> None:
    """Render markdown, replacing ![](filename.png) with st.image calls."""
    pattern = r"!\[([^\]]*)\]\(([^)]+)\)"
    parts = re.split(pattern, report)

    # parts = [text, alt1, src1, text, alt2, src2, ...]
    i = 0
    while i < len(parts):
        if i + 2 < len(parts) and (i % 3 == 1):
            # This is alt text, next is src
            alt = parts[i]
            src = parts[i + 1]
            image_path = os.path.join(output_dir, src)
            if os.path.exists(image_path):
                st.image(image_path, caption=alt or src)
            else:
                st.markdown(f"*[Image not found: {src}]*")
            i += 2
        else:
            # Regular markdown text
            if parts[i].strip():
                st.markdown(parts[i])
            i += 1
