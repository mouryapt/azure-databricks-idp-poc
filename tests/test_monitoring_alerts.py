"""
Tests for Azure Monitor alert rules and observability configuration.
"""

import json
import pytest
from pathlib import Path

MONITORING_MODULE = Path(__file__).parent.parent / "terraform" / "modules" / "monitoring"
ALERT_RULES_FILE  = Path(__file__).parent.parent / "monitoring" / "alert_rules.json"


class TestMonitoringModule:
    def test_module_exists(self):
        assert MONITORING_MODULE.exists()

    def test_main_tf_has_log_analytics_workspace(self):
        content = (MONITORING_MODULE / "main.tf").read_text()
        assert "azurerm_log_analytics_workspace" in content

    def test_main_tf_has_action_group(self):
        content = (MONITORING_MODULE / "main.tf").read_text()
        assert "azurerm_monitor_action_group" in content

    def test_main_tf_has_databricks_job_failure_alert(self):
        content = (MONITORING_MODULE / "main.tf").read_text()
        assert "databricks" in content.lower() and "failure" in content.lower()

    def test_main_tf_has_aks_pod_restart_alert(self):
        content = (MONITORING_MODULE / "main.tf").read_text()
        assert "aks" in content.lower() or "pod" in content.lower()

    def test_log_analytics_retention_days_configured(self):
        content = (MONITORING_MODULE / "main.tf").read_text()
        assert "retention_in_days" in content

    def test_action_group_has_email_receiver(self):
        content = (MONITORING_MODULE / "main.tf").read_text()
        assert "email_receiver" in content

    def test_outputs_include_log_analytics_workspace_id(self):
        content = (MONITORING_MODULE / "outputs.tf").read_text()
        assert "log_analytics_workspace_id" in content


class TestAlertRules:
    def test_alert_rules_file_exists(self):
        assert ALERT_RULES_FILE.exists()

    def test_alert_rules_is_valid_json(self):
        data = json.loads(ALERT_RULES_FILE.read_text())
        assert isinstance(data, dict)

    def test_alert_rules_has_rules_array(self):
        data = json.loads(ALERT_RULES_FILE.read_text())
        assert "alert_rules" in data
        assert len(data["alert_rules"]) >= 2

    def test_databricks_job_failure_alert_defined(self):
        data = json.loads(ALERT_RULES_FILE.read_text())
        names = [r["name"] for r in data["alert_rules"]]
        assert any("Databricks" in n and "Fail" in n for n in names)

    def test_aks_pod_restart_alert_defined(self):
        data = json.loads(ALERT_RULES_FILE.read_text())
        names = [r["name"] for r in data["alert_rules"]]
        assert any("AKS" in n or "pod" in n.lower() for n in names)

    def test_all_alerts_have_action_group(self):
        data = json.loads(ALERT_RULES_FILE.read_text())
        for rule in data["alert_rules"]:
            assert "action_group" in rule, f"Alert '{rule['name']}' missing action_group"

    def test_all_alerts_have_severity(self):
        data = json.loads(ALERT_RULES_FILE.read_text())
        for rule in data["alert_rules"]:
            assert "severity" in rule, f"Alert '{rule['name']}' missing severity"
            assert 0 <= rule["severity"] <= 4, f"Severity must be 0-4"

    def test_action_groups_defined(self):
        data = json.loads(ALERT_RULES_FILE.read_text())
        assert "action_groups" in data
        assert len(data["action_groups"]) >= 1
