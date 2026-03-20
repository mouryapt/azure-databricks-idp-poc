"""
Tests for GitHub Actions CI/CD workflow definitions.
"""

import pytest
import yaml
from pathlib import Path

GA_ROOT = Path(__file__).parent.parent / "github_actions"


def load_yaml(path: Path) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


class TestTerraformPlanWorkflow:
    WORKFLOW = GA_ROOT / "terraform-plan.yml"

    def test_workflow_file_exists(self):
        assert self.WORKFLOW.exists()

    def test_workflow_triggers_on_pull_request(self):
        wf = load_yaml(self.WORKFLOW)
        assert "pull_request" in wf.get("on", wf.get(True, {}))

    def test_workflow_uses_terraform_setup_action(self):
        content = self.WORKFLOW.read_text()
        assert "hashicorp/setup-terraform" in content

    def test_workflow_runs_terraform_validate(self):
        content = self.WORKFLOW.read_text()
        assert "terraform validate" in content

    def test_workflow_runs_terraform_plan(self):
        content = self.WORKFLOW.read_text()
        assert "terraform plan" in content

    def test_workflow_uses_matrix_strategy(self):
        wf = load_yaml(self.WORKFLOW)
        jobs = wf.get("jobs", {})
        for job_name, job_config in jobs.items():
            if "strategy" in job_config:
                assert "matrix" in job_config["strategy"]
                return
        pytest.fail("No matrix strategy found in terraform-plan workflow")

    def test_workflow_uses_azure_secrets(self):
        content = self.WORKFLOW.read_text()
        assert "AZURE_CLIENT_ID" in content or "ARM_CLIENT_ID" in content

    def test_workflow_uploads_plan_artifact(self):
        content = self.WORKFLOW.read_text()
        assert "upload-artifact" in content


class TestTerraformApplyWorkflow:
    WORKFLOW = GA_ROOT / "terraform-apply.yml"

    def test_workflow_file_exists(self):
        assert self.WORKFLOW.exists()

    def test_workflow_triggers_on_push_to_main(self):
        wf = load_yaml(self.WORKFLOW)
        on_config = wf.get("on", wf.get(True, {}))
        assert "push" in on_config

    def test_workflow_applies_dev_before_staging(self):
        wf = load_yaml(self.WORKFLOW)
        jobs = wf.get("jobs", {})
        staging_job = jobs.get("terraform-apply-staging", {})
        assert "needs" in staging_job

    def test_workflow_uses_auto_approve(self):
        content = self.WORKFLOW.read_text()
        assert "-auto-approve" in content


class TestDatabricksDeployWorkflow:
    WORKFLOW = GA_ROOT / "databricks-deploy.yml"

    def test_workflow_file_exists(self):
        assert self.WORKFLOW.exists()

    def test_workflow_deploys_cluster_policy(self):
        content = self.WORKFLOW.read_text()
        assert "cluster_polic" in content.lower()

    def test_workflow_deploys_ingestion_job(self):
        content = self.WORKFLOW.read_text()
        assert "ingestion_job" in content.lower() or "ingestion job" in content.lower()

    def test_workflow_uses_databricks_sdk(self):
        content = self.WORKFLOW.read_text()
        assert "databricks-sdk" in content or "databricks.sdk" in content

    def test_workflow_handles_update_and_create(self):
        content = self.WORKFLOW.read_text()
        # Should handle both creating new jobs and updating existing ones
        assert "create" in content and ("reset" in content or "update" in content)
