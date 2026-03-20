variable "resource_group_name"        { type = string }
variable "location"                    { type = string }
variable "prefix"                      { type = string }
variable "tags"                        { type = map(string) }
variable "databricks_workspace_id"     { type = string }
variable "aks_cluster_id"              { type = string }
variable "alert_email"                 { type = string; default = "mouryapt@gmail.com" }
