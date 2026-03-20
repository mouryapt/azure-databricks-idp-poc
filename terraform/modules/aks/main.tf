resource "azurerm_kubernetes_cluster" "backstage" {
  name                = "aks-${var.prefix}-backstage"
  resource_group_name = var.resource_group_name
  location            = var.location
  dns_prefix          = "aks-${var.prefix}"
  kubernetes_version  = "1.28"

  default_node_pool {
    name            = "systempool"
    node_count      = var.node_count
    vm_size         = var.vm_size
    os_disk_size_gb = 50
    type            = "VirtualMachineScaleSets"
  }

  identity {
    type = "SystemAssigned"
  }

  network_profile {
    network_plugin    = "azure"
    load_balancer_sku = "standard"
  }

  oms_agent {
    log_analytics_workspace_id = var.log_analytics_workspace_id
  }

  tags = var.tags
}
