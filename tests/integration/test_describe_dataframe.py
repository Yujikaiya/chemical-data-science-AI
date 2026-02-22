"""Integration tests for describe_dataframe module (real CSV parsing, no LLM)."""

from __future__ import annotations

import io

from src.modules.describe_dataframe import describe_dataframe


class TestDescribeDataframe:
    def test_basic_csv(self, csv_file_obj: io.BytesIO) -> None:
        result = describe_dataframe(file_object=csv_file_obj)
        assert isinstance(result, str)
        assert len(result) > 0
        # Should contain column info from df.info()
        assert "name" in result
        assert "score" in result

    def test_contains_statistics(self, csv_file_obj: io.BytesIO) -> None:
        result = describe_dataframe(file_object=csv_file_obj)
        # df.describe() should produce count, mean, etc.
        assert "count" in result or "mean" in result

    def test_contains_sample_rows(self, csv_file_obj: io.BytesIO) -> None:
        result = describe_dataframe(file_object=csv_file_obj)
        # Sample rows should include actual data values
        assert "Alice" in result or "Bob" in result or "Charlie" in result

    def test_with_real_sample_csv(self) -> None:
        """Test with the project's actual sample.csv file."""
        with open("data/sample.csv", "rb") as f:
            file_obj = io.BytesIO(f.read())
        result = describe_dataframe(file_object=file_obj)
        assert isinstance(result, str)
        assert "score" in result
        assert len(result) > 100
