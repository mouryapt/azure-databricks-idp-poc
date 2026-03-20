"""
Tests for AKS cluster configuration and Backstage catalog definitions.
"""

import pytest
import yaml
from pathlib import Path

AKS_MODULE    = Path(__file__).parent.parent / "terraform" / "modules" / "aks"
BACKSTAGE_DIR = Path(__file__).parent.parent / "backstage"


class TestAksModule:
    def test_module_exists(self):
        assert AKS_MODULE.exists()

    def test_main_tf_exists(self):
        assert (AKS_MODULE / "main.tf").exists()

    def test_aks_cluster_resource_defined(self):
        content = (AKS_MODULE / "main.tf").read_text()
        assert "azurerm_kubernetes_cluster" in content

    def test_aks_uses_system_assigned_identity(self):
        content = (AKS_MODULE / "main.tf").read_text()
        assert "SystemAssigned" in content

    def test_aks_has_oms_agent_for_monitoring(self):
        content = (AKS_MODULE / "main.tf").read_text()
        assert "oms_agent" in content

    def test_aks_uses_vmss_type(self):
        content = (AKS_MODULE / "main.tf").read_text()
        assert "VirtualMachineScaleSets" in content

    def test_aks_outputs_cluster_id(self):
        content = (AKS_MODULE / "outputs.tf").read_text()
        assert "cluster_id" in content

    def test_aks_outputs_cluster_name(self):
        content = (AKS_MODULE / "outputs.tf").read_text()
        assert "cluster_name" in content

    def test_aks_kube_config_output_is_sensitive(self):
        content = (AKS_MODULE / "outputs.tf").read_text()
        assert "sensitive = true" in content or "sensitive=true" in content


class TestBackstageCatalog:
    CATALOG = BACKSTAGE_DIR / "catalog-info.yaml"

    def test_catalog_file_exists(self):
        assert self.CATALOG.exists()

    def test_catalog_is_valid_yaml(self):
        content = self.CATALOG.read_text()
        # Multi-document YAML
        docs = list(yaml.safe_load_all(content))
        assert len(docs) > 0

    def test_catalog_has_system_definition(self):
        content = self.CATALOG.read_text()
        docs = list(yaml.safe_load_all(content))
        kinds = [d.get("kind") for d in docs if d]
        assert "System" in kinds

    def test_catalog_has_component_definitions(self):
        content = self.CATALOG.read_text()
        docs = list(yaml.safe_load_all(content))
        kinds = [d.get("kind") for d in docs if d]
        assert kinds.count("Component") >= 1

    def test_catalog_has_resource_definitions(self):
        content = self.CATALOG.read_text()
        docs = list(yaml.safe_load_all(content))
        kinds = [d.get("kind") for d in docs if d]
        assert "Resource" in kinds

    def test_catalog_has_api_definition(self):
        content = self.CATALOG.read_text()
        docs = list(yaml.safe_load_all(content))
        kinds = [d.get("kind") for d in docs if d]
        assert "API" in kinds

    def test_databricks_component_in_catalog(self):
        content = self.CATALOG.read_text()
        assert "databricks" in content.lower()

    def test_adls_resource_in_catalog(self):
        content = self.CATALOG.read_text()
        assert "adls" in content.lower() or "datalake" in content.lower()
