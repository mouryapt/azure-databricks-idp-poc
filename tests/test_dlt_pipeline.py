"""
Tests for Delta Live Tables pipeline — structure, data quality, and medallion pattern.
"""

import ast
import pytest
from pathlib import Path

PIPELINE_PATH = Path(__file__).parent.parent / "databricks" / "dlt_pipelines" / "medallion_pipeline.py"


@pytest.fixture
def pipeline_content():
    return PIPELINE_PATH.read_text(encoding="utf-8")


class TestPipelineStructure:
    def test_pipeline_file_exists(self):
        assert PIPELINE_PATH.exists()

    def test_pipeline_has_dlt_import(self, pipeline_content):
        assert "import dlt" in pipeline_content

    def test_pipeline_has_pyspark_functions(self, pipeline_content):
        assert "from pyspark.sql import functions" in pipeline_content

    def test_pipeline_has_three_layers(self, pipeline_content):
        assert "bronze" in pipeline_content.lower()
        assert "silver" in pipeline_content.lower()
        assert "gold" in pipeline_content.lower()

    def test_pipeline_has_dlt_table_decorators(self, pipeline_content):
        assert "@dlt.table(" in pipeline_content

    def test_pipeline_has_expect_decorators(self, pipeline_content):
        assert "@dlt.expect" in pipeline_content


class TestDataQuality:
    def test_bronze_has_no_quality_expectations(self, pipeline_content):
        # Bronze should ingest everything — no @dlt.expect decorator should appear
        # immediately before a bronze function definition (within 5 lines)
        lines = pipeline_content.split("\n")
        for i, line in enumerate(lines):
            if "def bronze_" in line:
                # Check the 5 lines preceding this function definition
                window_start = max(0, i - 5)
                preceding = lines[window_start:i]
                for preceding_line in preceding:
                    assert "@dlt.expect" not in preceding_line, \
                        "Bronze layer function should not have quality expectations (ingest raw)"

    def test_silver_has_expect_all_or_drop(self, pipeline_content):
        assert "@dlt.expect_all_or_drop" in pipeline_content

    def test_silver_validates_not_null_constraints(self, pipeline_content):
        assert "IS NOT NULL" in pipeline_content

    def test_silver_deduplicates(self, pipeline_content):
        assert "dropDuplicates" in pipeline_content

    def test_gold_produces_aggregated_output(self, pipeline_content):
        assert "groupBy" in pipeline_content
        assert ".agg(" in pipeline_content


class TestDeltaOptimization:
    def test_pipeline_uses_optimize_write(self, pipeline_content):
        assert "optimizeWrite" in pipeline_content or "autoOptimize" in pipeline_content

    def test_pipeline_uses_auto_compact(self, pipeline_content):
        assert "autoCompact" in pipeline_content

    def test_bronze_uses_cloud_files_for_incremental_load(self, pipeline_content):
        assert "cloudFiles" in pipeline_content

    def test_silver_uses_read_stream(self, pipeline_content):
        assert "dlt.read_stream" in pipeline_content

    def test_gold_uses_dlt_read_for_batch(self, pipeline_content):
        # Gold aggregations use dlt.read (not stream) for complete recalculation
        assert "dlt.read(" in pipeline_content
