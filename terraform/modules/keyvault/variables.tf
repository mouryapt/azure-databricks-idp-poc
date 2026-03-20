variable "resource_group_name"   { type = string }
variable "location"              { type = string }
variable "prefix"                { type = string }
variable "tenant_id"             { type = string }
variable "tags"                  { type = map(string) }
variable "databricks_object_id"  {
  type    = string
  default = ""
}
