"""
Tests for Databricks cluster policy compliance and cost controls.
"""

import json
import pytest
from pathlib import Path

POLICY_PATH = Path(__file__).parent.parent / "databricks" / "cluster_policies" / "standard_policy.json"


@pytest.fixture
def policy():
    return json.loads(POLICY_PATH.read_text())


class TestCostControls:
    def test_autotermination_is_enforced(self, policy):
        assert "autotermination_minutes" in policy
        assert policy["autotermination_minutes"]["type"] == "fixed"

    def test_autotermination_max_60_minutes(self, policy):
        assert policy["autotermination_minutes"]["value"] <= 60

    def test_spot_instances_used_for_cost_savings(self, policy):
        key = "azure_attributes.availability"
        assert key in policy
        assert "SPOT" in policy[key]["value"]

    def test_elastic_disk_enabled(self, policy):
        assert policy.get("enable_elastic_disk", {}).get("value") is True

    def test_node_types_are_cost_appropriate(self, policy):
        allowed = policy["node_type_id"]["values"]
        # Should not include very large expensive VMs
        expensive_sizes = ["Standard_L", "Standard_H", "Standard_M"]
        for node_type in allowed:
            for expensive in expensive_sizes:
                assert not node_type.startswith(expensive), \
                    f"Expensive VM type {node_type} should not be in allowlist"


class TestGovernanceTags:
    def test_managed_by_tag_is_terraform(self, policy):
        assert policy["custom_tags.managed-by"]["value"] == "terraform"

    def test_team_tag_is_platform(self, policy):
        assert policy["custom_tags.team"]["value"] == "platform"


class TestPerformanceConfig:
    def test_delta_optimize_write_enabled(self, policy):
        key = "spark_conf.spark.databricks.delta.optimizeWrite.enabled"
        assert key in policy
        assert policy[key]["value"] == "true"

    def test_delta_auto_compact_enabled(self, policy):
        key = "spark_conf.spark.databricks.delta.autoCompact.enabled"
        assert key in policy
        assert policy[key]["value"] == "true"

    def test_spark_version_is_lts(self, policy):
        version = policy["spark_version"]["value"]
        # LTS versions contain the pattern x.x.x-scala
        assert "scala" in version
