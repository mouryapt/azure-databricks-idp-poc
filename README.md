# azure-databricks-idp-poc

**Azure Databricks Internal Developer Platform POC**

A production-pattern demonstration of a cloud-native data platform built on Microsoft Azure, featuring:

- **Azure Databricks** workspace provisioned via Terraform with Unity Catalog, cluster policies, and job orchestration
- **Medallion Architecture** — Bronze / Silver / Gold Delta Lake layers with Delta Live Tables pipeline definitions
- **GitHub Actions CI/CD** — automated Databricks job deployment, DLT pipeline promotion across dev/staging/prod
- **AKS-hosted developer portal** — Backstage configuration for data platform self-service catalog
- **Azure Monitor observability** — Log Analytics workspace, custom alert rules for Databricks job failures and AKS pod health
- **RBAC & Azure Policy governance** — Unity Catalog privilege assignments, Key Vault access policies, AKS RBAC bindings

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│  GitHub Actions CI/CD                                       │
│  (Terraform plan/apply + Databricks job deploy + DLT promo) │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────▼────────────┐
        │  Azure Platform         │
        │  ├─ Databricks Workspace│
        │  │   ├─ Unity Catalog   │
        │  │   ├─ Cluster Pools   │
        │  │   └─ DLT Pipelines   │
        │  ├─ ADLS Gen2 (3 layers)│
        │  ├─ AKS (Backstage IDP) │
        │  ├─ Azure Key Vault     │
        │  └─ Azure Monitor/LA    │
        └─────────────────────────┘
```

## Repository Structure

```
azure-databricks-idp-poc/
├── terraform/
│   ├── main.tf                   # Root module
│   ├── variables.tf
│   ├── outputs.tf
│   ├── modules/
│   │   ├── databricks/           # Workspace, cluster policies, Unity Catalog
│   │   ├── adls/                 # Storage accounts, containers (Bronze/Silver/Gold)
│   │   ├── aks/                  # AKS cluster for Backstage
│   │   ├── keyvault/             # Key Vault + access policies
│   │   └── monitoring/           # Log Analytics, Azure Monitor alerts
│   └── environments/
│       ├── dev.tfvars
│       ├── staging.tfvars
│       └── prod.tfvars
├── databricks/
│   ├── cluster_policies/
│   │   └── standard_policy.json
│   ├── jobs/
│   │   └── ingestion_job.json
│   └── dlt_pipelines/
│       └── medallion_pipeline.py  # Bronze → Silver → Gold DLT pipeline
├── backstage/
│   ├── catalog-info.yaml          # Data platform component catalog
│   └── app-config.yaml
├── github_actions/
│   ├── terraform-plan.yml
│   ├── terraform-apply.yml
│   └── databricks-deploy.yml
├── monitoring/
│   └── alert_rules.json
├── tests/
│   ├── test_terraform_modules.py
│   ├── test_databricks_config.py
│   ├── test_adls_medallion.py
│   ├── test_cluster_policies.py
│   ├── test_unity_catalog.py
│   ├── test_dlt_pipeline.py
│   ├── test_github_actions_ci.py
│   ├── test_keyvault_integration.py
│   ├── test_aks_backstage.py
│   ├── test_monitoring_alerts.py
│   └── test_rbac_governance.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.9+
- Terraform >= 1.5
- Azure CLI (`az login`)
- Databricks CLI
- `kubectl` (for AKS)

## Quick Start

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run all tests
pytest tests/ -v

# Terraform init and plan (dev environment)
cd terraform
terraform init
terraform plan -var-file=environments/dev.tfvars

# Deploy Databricks jobs via GitHub Actions
# Push to feature branch → CI runs terraform plan
# Merge to main → CD applies and deploys Databricks jobs
```

## Key Platform Capabilities Demonstrated

| Capability | Implementation |
|---|---|
| Databricks workspace provisioning | Terraform `databricks` provider |
| Unity Catalog setup | Metastore, catalog, schema, grants |
| Medallion architecture | Delta Lake Bronze/Silver/Gold via DLT |
| Developer self-service | Backstage catalog on AKS |
| CI/CD for data pipelines | GitHub Actions + Databricks CLI |
| Secrets management | Azure Key Vault + Databricks secret scopes |
| Observability | Azure Monitor + Log Analytics alerts |
| RBAC governance | Unity Catalog + Azure RBAC via Terraform |

## Tests

The test suite covers 30+ scenarios across all platform components:

```bash
pytest tests/ -v --tb=short
```

See `tests/` directory for full coverage.

## Author

Mourya Padmanabhuni — [GitHub](https://github.com/mouryapt) | [LinkedIn](https://www.linkedin.com/in/mourya-padmanabhuni/)
