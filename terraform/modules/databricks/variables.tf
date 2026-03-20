variable "resource_group_name" { type = string }
variable "location"            { type = string }
variable "prefix"              { type = string }
variable "adls_account_name"   { type = string }
variable "keyvault_id"         { type = string }
variable "keyvault_uri"        { type = string }
variable "tags"                { type = map(string) }
variable "unity_catalog_metastore_id" {
  type    = string
  default = ""
}
