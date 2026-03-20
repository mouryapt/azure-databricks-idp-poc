output "databricks_workspace_url" {
  description = "Databricks workspace URL"
  value       = module.databricks.workspace_url
}

output "databricks_workspace_resource_id" {
  description = "Databricks workspace Azure resource ID"
  value       = module.databricks.workspace_resource_id
}

output "adls_storage_account_name" {
  description = "ADLS Gen2 storage account name"
  value       = module.adls.storage_account_name
}

output "adls_dfs_endpoint" {
  description = "ADLS Gen2 DFS endpoint"
  value       = module.adls.dfs_endpoint
}

output "keyvault_uri" {
  description = "Azure Key Vault URI"
  value       = module.keyvault.keyvault_uri
}

output "aks_cluster_name" {
  description = "AKS cluster name (hosts Backstage IDP)"
  value       = module.aks.cluster_name
}

output "log_analytics_workspace_id" {
  description = "Log Analytics workspace ID"
  value       = module.monitoring.log_analytics_workspace_id
}
