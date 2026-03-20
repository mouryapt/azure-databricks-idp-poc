"""
Tests for RBAC and governance configuration across Terraform modules.
"""

import pytest
from pathlib import Path

TF_ROOT    = Path(__file__).parent.parent / "terraform"
DBX_MODULE = TF_ROOT / "modules" / "databricks"
KV_MODULE  = TF_ROOT / "modules" / "keyvault"
AKS_MODULE = TF_ROOT / "modules" / "aks"


class TestRbacConfig:
    def test_key_vault_has_access_policies(self):
        content = (KV_MODULE / "main.tf").read_text()
        assert "access_policy" in content

    def test_key_vault_least_privilege_secret_access(self):
        content = (KV_MODULE / "main.tf").read_text()
        # Databricks should only have Get and List, not Set/Delete
        assert '"Get"' in content and '"List"' in content

    def test_databricks_uses_private_networking(self):
        content = (DBX_MODULE / "main.tf").read_text()
        assert "no_public_ip" in content

    def test_databricks_workspace_has_tags(self):
        content = (DBX_MODULE / "main.tf").read_text()
        assert "tags" in content

    def test_aks_uses_managed_identity_not_service_principal(self):
        content = (AKS_MODULE / "main.tf").read_text()
        assert "SystemAssigned" in content
        # Should NOT use service_principal block
        assert "service_principal" not in content

    def test_aks_kube_config_is_sensitive_output(self):
        content = (AKS_MODULE / "outputs.tf").read_text()
        assert "sensitive = true" in content


class TestGovernanceFramework:
    def test_all_modules_have_tags_variable(self):
        modules = ["databricks", "adls", "keyvault", "aks", "monitoring"]
        for module in modules:
            path = TF_ROOT / "modules" / module / "variables.tf"
            assert path.exists(), f"variables.tf missing for {module}"
            content = path.read_text()
            assert 'variable "tags"' in content, f"tags variable missing in {module}"

    def test_root_module_has_common_tags(self):
        content = (TF_ROOT / "main.tf").read_text()
        assert "common_tags" in content or "tags" in content

    def test_resource_group_defined_at_root(self):
        content = (TF_ROOT / "main.tf").read_text()
        assert "azurerm_resource_group" in content

    def test_environment_variable_has_validation(self):
        content = (TF_ROOT / "variables.tf").read_text()
        assert "validation" in content

    def test_data_containers_are_private(self):
        content = (TF_ROOT / "modules" / "adls" / "main.tf").read_text()
        # All containers should use private access
        assert "container_access_type" in content
        assert '"private"' in content
