"""
Tests for Azure Key Vault integration with Databricks secret scopes.
"""

import pytest
from pathlib import Path

KV_MODULE  = Path(__file__).parent.parent / "terraform" / "modules" / "keyvault"
DBX_MODULE = Path(__file__).parent.parent / "terraform" / "modules" / "databricks"


class TestKeyVaultModule:
    def test_module_exists(self):
        assert KV_MODULE.exists()

    def test_main_tf_exists(self):
        assert (KV_MODULE / "main.tf").exists()

    def test_key_vault_resource_defined(self):
        content = (KV_MODULE / "main.tf").read_text()
        assert "azurerm_key_vault" in content

    def test_soft_delete_retention_configured(self):
        content = (KV_MODULE / "main.tf").read_text()
        assert "soft_delete_retention_days" in content

    def test_access_policy_defined(self):
        content = (KV_MODULE / "main.tf").read_text()
        assert "access_policy" in content

    def test_secret_permissions_include_get_and_list(self):
        content = (KV_MODULE / "main.tf").read_text()
        assert '"Get"' in content and '"List"' in content

    def test_databricks_access_policy_defined(self):
        content = (KV_MODULE / "main.tf").read_text()
        assert "azurerm_key_vault_access_policy" in content

    def test_outputs_include_keyvault_id(self):
        content = (KV_MODULE / "outputs.tf").read_text()
        assert "keyvault_id" in content

    def test_outputs_include_keyvault_uri(self):
        content = (KV_MODULE / "outputs.tf").read_text()
        assert "keyvault_uri" in content or "vault_uri" in content


class TestDatabricksSecretScope:
    def test_secret_scope_defined_in_databricks_module(self):
        content = (DBX_MODULE / "main.tf").read_text()
        assert "databricks_secret_scope" in content

    def test_secret_scope_type_is_keyvault(self):
        content = (DBX_MODULE / "main.tf").read_text()
        assert "keyvault_metadata" in content

    def test_secret_scope_references_keyvault_id(self):
        content = (DBX_MODULE / "main.tf").read_text()
        assert "keyvault_id" in content

    def test_secret_scope_has_dns_name(self):
        content = (DBX_MODULE / "main.tf").read_text()
        assert "dns_name" in content or "keyvault_uri" in content
