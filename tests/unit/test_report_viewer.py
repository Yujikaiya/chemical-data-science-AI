"""Unit tests for report_viewer helpers (_create_zip)."""

from __future__ import annotations

import os
import tempfile
import zipfile

from src.web.components.report_viewer import _create_zip


class TestCreateZip:
    def test_zip_contains_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            zip_bytes = _create_zip("# Report\nHello", tmpdir)
            import io
            with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
                assert "report.md" in zf.namelist()
                assert zf.read("report.md").decode() == "# Report\nHello"

    def test_zip_includes_png_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create dummy PNG files
            for name in ["chart1.png", "chart2.png"]:
                with open(os.path.join(tmpdir, name), "wb") as f:
                    f.write(b"fake-png-data")
            # Create a non-PNG file (should be excluded)
            with open(os.path.join(tmpdir, "notes.txt"), "w") as f:
                f.write("text")

            zip_bytes = _create_zip("report", tmpdir)
            import io
            with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
                names = zf.namelist()
                assert "report.md" in names
                assert "chart1.png" in names
                assert "chart2.png" in names
                assert "notes.txt" not in names

    def test_zip_with_no_output_dir(self) -> None:
        """Non-existent output_dir should still produce a ZIP with report.md."""
        zip_bytes = _create_zip("content", "/nonexistent/path")
        import io
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            assert zf.namelist() == ["report.md"]

    def test_zip_with_empty_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            zip_bytes = _create_zip("report text", tmpdir)
            import io
            with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
                assert zf.namelist() == ["report.md"]

    def test_zip_png_case_insensitive(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with open(os.path.join(tmpdir, "Chart.PNG"), "wb") as f:
                f.write(b"data")
            zip_bytes = _create_zip("report", tmpdir)
            import io
            with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
                assert "Chart.PNG" in zf.namelist()
