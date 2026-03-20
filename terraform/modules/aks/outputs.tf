output "cluster_id"   { value = azurerm_kubernetes_cluster.backstage.id }
output "cluster_name" { value = azurerm_kubernetes_cluster.backstage.name }
output "kube_config"  {
  value     = azurerm_kubernetes_cluster.backstage.kube_config_raw
  sensitive = true
}
