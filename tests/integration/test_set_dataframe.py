"""Integration tests for set_dataframe with mock sandbox."""

from __future__ import annotations

import io

from src.modules.set_dataframe import set_dataframe

from tests.conftest import MockSandbox


class TestSetDataframe:
    def test_uploads_file_to_sandbox(
        self, mock_sandbox: MockSandbox, csv_bytes: bytes
    ) -> None:
        set_dataframe(sandbox=mock_sandbox, file_object=io.BytesIO(csv_bytes))
        assert "/home/data.csv" in mock_sandbox.uploaded_files
        assert mock_sandbox.uploaded_files["/home/data.csv"] == csv_bytes

    def test_runs_pandas_import(
        self, mock_sandbox: MockSandbox, csv_bytes: bytes
    ) -> None:
        set_dataframe(sandbox=mock_sandbox, file_object=io.BytesIO(csv_bytes))
        assert len(mock_sandbox.executed_code) == 1
        assert "pd.read_csv" in mock_sandbox.executed_code[0]

    def test_custom_remote_path(
        self, mock_sandbox: MockSandbox, csv_bytes: bytes
    ) -> None:
        set_dataframe(
            sandbox=mock_sandbox,
            file_object=io.BytesIO(csv_bytes),
            remote_data_path="/custom/path.csv",
        )
        assert "/custom/path.csv" in mock_sandbox.uploaded_files
        assert "path.csv" in mock_sandbox.executed_code[0]
