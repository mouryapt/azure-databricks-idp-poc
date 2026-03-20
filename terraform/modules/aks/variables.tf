variable "resource_group_name"        { type = string }
variable "location"                    { type = string }
variable "prefix"                      { type = string }
variable "tags"                        { type = map(string) }
variable "node_count"                  { type = number; default = 2 }
variable "vm_size"                     { type = string; default = "Standard_D2s_v3" }
variable "log_analytics_workspace_id"  { type = string; default = "" }
