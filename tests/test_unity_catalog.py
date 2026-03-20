"""
Tests for Unity Catalog configuration in Terraform Databricks module.
"""

import pytest
from pathlib import Path

DBX_MODULE = Path(__file__).parent.parent / "terraform" / "modules" / "databricks"


class TestUnityCatalog:
    def test_module_main_tf_exists(self):
        assert (DBX_MODULE / "main.tf").exists()

    def test_metastore_assignment_present(self):
        content = (DBX_MODULE / "main.tf").read_text()
        assert "databricks_metastore_assignment" in content

    def test_workspace_references_metastore(self):
        content = (DBX_MODULE / "main.tf").read_text()
        assert "metastore_id" in content

    def test_workspace_id_used_for_assignment(self):
        content = (DBX_MODULE / "main.tf").read_text()
        assert "workspace_id" in content

    def test_secret_scope_uses_keyvault(self):
        content = (DBX_MODULE / "main.tf").read_text()
        assert "keyvault_metadata" in content

    def test_secret_scope_references_keyvault_uri(self):
        content = (DBX_MODULE / "main.tf").read_text()
        assert "keyvault_uri" in content or "dns_name" in content

    def test_variables_include_keyvault_id(self):
        content = (DBX_MODULE / "variables.tf").read_text()
        assert 'variable "keyvault_id"' in content

    def test_variables_include_keyvault_uri(self):
        content = (DBX_MODULE / "variables.tf").read_text()
        assert 'variable "keyvault_uri"' in content
