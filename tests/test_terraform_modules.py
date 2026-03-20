"""
Tests for Terraform module configurations.
Validates HCL structure, required resources, variable definitions, and output completeness.
"""

import json
import os
import pytest
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
TF_ROOT   = REPO_ROOT / "terraform"


def read_tf_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class TestRootModule:
    def test_main_tf_exists(self):
        assert (TF_ROOT / "main.tf").exists(), "root main.tf must exist"

    def test_variables_tf_exists(self):
        assert (TF_ROOT / "variables.tf").exists(), "root variables.tf must exist"

    def test_outputs_tf_exists(self):
        assert (TF_ROOT / "outputs.tf").exists(), "root outputs.tf must exist"

    def test_main_tf_contains_azurerm_provider(self):
        content = read_tf_file(TF_ROOT / "main.tf")
        assert 'provider "azurerm"' in content

    def test_main_tf_contains_databricks_provider(self):
        content = read_tf_file(TF_ROOT / "main.tf")
        assert 'provider "databricks"' in content

    def test_main_tf_contains_resource_group(self):
        content = read_tf_file(TF_ROOT / "main.tf")
        assert "azurerm_resource_group" in content

    def test_main_tf_calls_databricks_module(self):
        content = read_tf_file(TF_ROOT / "main.tf")
        assert 'module "databricks"' in content

    def test_main_tf_calls_adls_module(self):
        content = read_tf_file(TF_ROOT / "main.tf")
        assert 'module "adls"' in content

    def test_main_tf_calls_aks_module(self):
        content = read_tf_file(TF_ROOT / "main.tf")
        assert 'module "aks"' in content

    def test_main_tf_calls_monitoring_module(self):
        content = read_tf_file(TF_ROOT / "main.tf")
        assert 'module "monitoring"' in content

    def test_main_tf_calls_keyvault_module(self):
        content = read_tf_file(TF_ROOT / "main.tf")
        assert 'module "keyvault"' in content

    def test_main_tf_has_backend_config(self):
        content = read_tf_file(TF_ROOT / "main.tf")
        assert 'backend "azurerm"' in content

    def test_variables_tf_has_environment(self):
        content = read_tf_file(TF_ROOT / "variables.tf")
        assert 'variable "environment"' in content

    def test_variables_tf_environment_has_validation(self):
        content = read_tf_file(TF_ROOT / "variables.tf")
        assert "validation" in content

    def test_variables_tf_has_location(self):
        content = read_tf_file(TF_ROOT / "variables.tf")
        assert 'variable "location"' in content

    def test_outputs_tf_has_workspace_url(self):
        content = read_tf_file(TF_ROOT / "outputs.tf")
        assert "databricks_workspace_url" in content

    def test_outputs_tf_has_adls_endpoint(self):
        content = read_tf_file(TF_ROOT / "outputs.tf")
        assert "adls_dfs_endpoint" in content


class TestDatabricksModule:
    MODULE = TF_ROOT / "modules" / "databricks"

    def test_module_directory_exists(self):
        assert self.MODULE.exists()

    def test_main_tf_has_workspace_resource(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert "azurerm_databricks_workspace" in content

    def test_main_tf_has_cluster_policy(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert "databricks_cluster_policy" in content

    def test_main_tf_has_secret_scope(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert "databricks_secret_scope" in content

    def test_main_tf_workspace_is_premium_sku(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert '"premium"' in content

    def test_main_tf_has_no_public_ip(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert "no_public_ip" in content

    def test_cluster_policy_has_autotermination(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert "autotermination_minutes" in content

    def test_cluster_policy_uses_spot_instances(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert "SPOT_WITH_FALLBACK_AZURE" in content

    def test_outputs_tf_has_workspace_url(self):
        content = read_tf_file(self.MODULE / "outputs.tf")
        assert "workspace_url" in content


class TestAdlsModule:
    MODULE = TF_ROOT / "modules" / "adls"

    def test_module_directory_exists(self):
        assert self.MODULE.exists()

    def test_main_tf_has_storage_account(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert "azurerm_storage_account" in content

    def test_main_tf_has_hns_enabled(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert "is_hns_enabled" in content
        assert "true" in content

    def test_main_tf_has_bronze_container(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert '"bronze"' in content

    def test_main_tf_has_silver_container(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert '"silver"' in content

    def test_main_tf_has_gold_container(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert '"gold"' in content

    def test_main_tf_has_checkpoints_container(self):
        content = read_tf_file(self.MODULE / "main.tf")
        assert '"checkpoints"' in content


class TestEnvironmentFiles:
    ENVS = TF_ROOT / "environments"

    def test_dev_tfvars_exists(self):
        assert (self.ENVS / "dev.tfvars").exists()

    def test_staging_tfvars_exists(self):
        assert (self.ENVS / "staging.tfvars").exists()

    def test_prod_tfvars_exists(self):
        assert (self.ENVS / "prod.tfvars").exists()

    def test_dev_environment_value(self):
        content = read_tf_file(self.ENVS / "dev.tfvars")
        assert 'environment    = "dev"' in content

    def test_prod_environment_value(self):
        content = read_tf_file(self.ENVS / "prod.tfvars")
        assert 'environment    = "prod"' in content
