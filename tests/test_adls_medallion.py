"""
Tests for ADLS Gen2 Medallion architecture configuration.
Validates Bronze/Silver/Gold layer definitions in Terraform and DLT pipeline.
"""

import pytest
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
ADLS_MODULE = REPO_ROOT / "terraform" / "modules" / "adls"
DLT_PIPELINE = REPO_ROOT / "databricks" / "dlt_pipelines" / "medallion_pipeline.py"


class TestAdlsMedallionLayers:
    def test_adls_module_main_exists(self):
        assert (ADLS_MODULE / "main.tf").exists()

    def test_bronze_container_defined(self):
        content = (ADLS_MODULE / "main.tf").read_text()
        assert '"bronze"' in content

    def test_silver_container_defined(self):
        content = (ADLS_MODULE / "main.tf").read_text()
        assert '"silver"' in content

    def test_gold_container_defined(self):
        content = (ADLS_MODULE / "main.tf").read_text()
        assert '"gold"' in content

    def test_checkpoints_container_defined(self):
        content = (ADLS_MODULE / "main.tf").read_text()
        assert '"checkpoints"' in content

    def test_all_containers_are_private(self):
        content = (ADLS_MODULE / "main.tf").read_text()
        # Should not have public access
        assert "blob" not in content.lower().replace("blob_properties", "")

    def test_versioning_enabled(self):
        content = (ADLS_MODULE / "main.tf").read_text()
        assert "versioning_enabled" in content

    def test_soft_delete_retention_configured(self):
        content = (ADLS_MODULE / "main.tf").read_text()
        assert "delete_retention_policy" in content


class TestDltMedallionPipeline:
    def test_pipeline_file_exists(self):
        assert DLT_PIPELINE.exists()

    def test_pipeline_imports_dlt(self):
        content = DLT_PIPELINE.read_text()
        assert "import dlt" in content

    def test_pipeline_has_bronze_table(self):
        content = DLT_PIPELINE.read_text()
        assert "bronze_events_raw" in content or "bronze_customers_raw" in content

    def test_pipeline_has_silver_table(self):
        content = DLT_PIPELINE.read_text()
        assert "silver_events_cleaned" in content or "silver_customers_cleaned" in content

    def test_pipeline_has_gold_table(self):
        content = DLT_PIPELINE.read_text()
        assert "gold_daily_event_summary" in content or "gold_customer_event_360" in content

    def test_pipeline_uses_cloudfiles_for_bronze(self):
        content = DLT_PIPELINE.read_text()
        assert "cloudFiles" in content

    def test_pipeline_has_data_quality_expectations(self):
        content = DLT_PIPELINE.read_text()
        assert "@dlt.expect_all_or_drop" in content

    def test_pipeline_uses_abfss_protocol(self):
        content = DLT_PIPELINE.read_text()
        assert "abfss://" in content

    def test_pipeline_has_dlt_read_stream(self):
        content = DLT_PIPELINE.read_text()
        assert "dlt.read_stream" in content

    def test_pipeline_drops_duplicates(self):
        content = DLT_PIPELINE.read_text()
        assert "dropDuplicates" in content

    def test_pipeline_masks_pii(self):
        content = DLT_PIPELINE.read_text()
        # Email should be masked in silver layer
        assert "***@***" in content or "PII mask" in content

    def test_gold_layer_produces_aggregations(self):
        content = DLT_PIPELINE.read_text()
        assert "groupBy" in content and "agg" in content

    def test_pipeline_has_table_properties(self):
        content = DLT_PIPELINE.read_text()
        assert "table_properties" in content
