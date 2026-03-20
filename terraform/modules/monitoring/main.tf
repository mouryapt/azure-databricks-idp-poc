resource "azurerm_log_analytics_workspace" "this" {
  name                = "law-${var.prefix}"
  resource_group_name = var.resource_group_name
  location            = var.location
  sku                 = "PerGB2018"
  retention_in_days   = 30
  tags                = var.tags
}

resource "azurerm_monitor_action_group" "platform_alerts" {
  name                = "ag-${var.prefix}-platform"
  resource_group_name = var.resource_group_name
  short_name          = "platform"

  email_receiver {
    name          = "platform-engineer"
    email_address = var.alert_email
  }
}

# Alert: Databricks job failure
resource "azurerm_monitor_scheduled_query_rules_alert_v2" "databricks_job_failure" {
  name                = "alert-databricks-job-failure"
  resource_group_name = var.resource_group_name
  location            = var.location
  description         = "Fires when a Databricks job fails"
  severity            = 2
  enabled             = true

  scopes = [azurerm_log_analytics_workspace.this.id]

  window_duration      = "PT5M"
  evaluation_frequency = "PT5M"

  criteria {
    query                   = <<-QUERY
      AzureDiagnostics
      | where ResourceType == "DATABRICKS"
      | where OperationName == "jobs.runs.submit"
      | where ResultType == "Failed"
      | count
    QUERY
    time_aggregation_method = "Count"
    threshold               = 0
    operator                = "GreaterThan"
  }

  action {
    action_groups = [azurerm_monitor_action_group.platform_alerts.id]
  }

  tags = var.tags
}

# Alert: AKS pod restart threshold
resource "azurerm_monitor_metric_alert" "aks_pod_restarts" {
  name                = "alert-aks-pod-restarts"
  resource_group_name = var.resource_group_name
  scopes              = [var.aks_cluster_id]
  description         = "Fires when AKS pod restart count exceeds threshold"
  severity            = 2

  criteria {
    metric_namespace = "Insights.Container/pods"
    metric_name      = "restartingContainerCount"
    aggregation      = "Average"
    operator         = "GreaterThan"
    threshold        = 5
  }

  action {
    action_group_id = azurerm_monitor_action_group.platform_alerts.id
  }

  tags = var.tags
}
