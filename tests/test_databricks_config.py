"""
Tests for Databricks configuration files — jobs, cluster policies, DLT pipelines.
"""

import json
import pytest
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
DBX_ROOT  = REPO_ROOT / "databricks"


class TestClusterPolicy:
    POLICY_PATH = DBX_ROOT / "cluster_policies" / "standard_policy.json"

    def test_policy_file_exists(self):
        assert self.POLICY_PATH.exists()

    def test_policy_is_valid_json(self):
        policy = json.loads(self.POLICY_PATH.read_text())
        assert isinstance(policy, dict)

    def test_policy_has_spark_version(self):
        policy = json.loads(self.POLICY_PATH.read_text())
        assert "spark_version" in policy

    def test_policy_spark_version_is_fixed(self):
        policy = json.loads(self.POLICY_PATH.read_text())
        assert policy["spark_version"]["type"] == "fixed"

    def test_policy_has_autotermination(self):
        policy = json.loads(self.POLICY_PATH.read_text())
        assert "autotermination_minutes" in policy

    def test_policy_autotermination_is_60_or_less(self):
        policy = json.loads(self.POLICY_PATH.read_text())
        assert policy["autotermination_minutes"]["value"] <= 60

    def test_policy_uses_spot_with_fallback(self):
        policy = json.loads(self.POLICY_PATH.read_text())
        availability_key = "azure_attributes.availability"
        assert availability_key in policy
        assert "SPOT" in policy[availability_key]["value"]

    def test_policy_has_node_type_allowlist(self):
        policy = json.loads(self.POLICY_PATH.read_text())
        assert "node_type_id" in policy
        assert policy["node_type_id"]["type"] == "allowlist"

    def test_policy_has_managed_by_tag(self):
        policy = json.loads(self.POLICY_PATH.read_text())
        tag_key = "custom_tags.managed-by"
        assert tag_key in policy
        assert policy[tag_key]["value"] == "terraform"

    def test_policy_enables_delta_optimize_write(self):
        policy = json.loads(self.POLICY_PATH.read_text())
        opt_key = "spark_conf.spark.databricks.delta.optimizeWrite.enabled"
        assert opt_key in policy


class TestIngestionJob:
    JOB_PATH = DBX_ROOT / "jobs" / "ingestion_job.json"

    def test_job_file_exists(self):
        assert self.JOB_PATH.exists()

    def test_job_is_valid_json(self):
        job = json.loads(self.JOB_PATH.read_text())
        assert isinstance(job, dict)

    def test_job_has_name(self):
        job = json.loads(self.JOB_PATH.read_text())
        assert "name" in job
        assert len(job["name"]) > 0

    def test_job_has_tasks(self):
        job = json.loads(self.JOB_PATH.read_text())
        assert "tasks" in job
        assert len(job["tasks"]) >= 2

    def test_job_has_validate_bronze_task(self):
        job = json.loads(self.JOB_PATH.read_text())
        task_keys = [t["task_key"] for t in job["tasks"]]
        assert "validate-bronze-schema" in task_keys

    def test_job_has_dlt_pipeline_task(self):
        job = json.loads(self.JOB_PATH.read_text())
        task_keys = [t["task_key"] for t in job["tasks"]]
        assert "run-dlt-pipeline" in task_keys

    def test_job_has_quality_check_task(self):
        job = json.loads(self.JOB_PATH.read_text())
        task_keys = [t["task_key"] for t in job["tasks"]]
        assert "post-load-quality-check" in task_keys

    def test_dlt_task_depends_on_validate(self):
        job = json.loads(self.JOB_PATH.read_text())
        dlt_task = next(t for t in job["tasks"] if t["task_key"] == "run-dlt-pipeline")
        depends_on_keys = [d["task_key"] for d in dlt_task.get("depends_on", [])]
        assert "validate-bronze-schema" in depends_on_keys

    def test_job_has_schedule(self):
        job = json.loads(self.JOB_PATH.read_text())
        assert "schedule" in job

    def test_job_schedule_is_london_timezone(self):
        job = json.loads(self.JOB_PATH.read_text())
        assert job["schedule"]["timezone_id"] == "Europe/London"

    def test_job_has_max_concurrent_runs_1(self):
        job = json.loads(self.JOB_PATH.read_text())
        assert job.get("max_concurrent_runs") == 1

    def test_job_has_email_notifications_on_failure(self):
        job = json.loads(self.JOB_PATH.read_text())
        assert "email_notifications" in job
        assert "on_failure" in job["email_notifications"]
