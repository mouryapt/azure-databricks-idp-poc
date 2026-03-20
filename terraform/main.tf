terraform {
  required_version = ">= 1.5"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.80"
    }
    databricks = {
      source  = "databricks/databricks"
      version = "~> 1.35"
    }
  }
  backend "azurerm" {
    resource_group_name  = "rg-tfstate"
    storage_account_name = "sttfstate"
    container_name       = "tfstate"
    key                  = "azure-databricks-idp-poc.tfstate"
  }
}

provider "azurerm" {
  features {
    key_vault {
      purge_soft_delete_on_destroy = false
    }
  }
}

provider "databricks" {
  azure_workspace_resource_id = module.databricks.workspace_resource_id
}

locals {
  env         = var.environment
  prefix      = "dbidp-${local.env}"
  common_tags = {
    Environment  = var.environment
    Project      = "azure-databricks-idp-poc"
    ManagedBy    = "terraform"
    CostCenter   = "platform-engineering"
  }
}

resource "azurerm_resource_group" "main" {
  name     = "rg-${local.prefix}"
  location = var.location
  tags     = local.common_tags
}

module "adls" {
  source              = "./modules/adls"
  resource_group_name = azurerm_resource_group.main.name
  location            = var.location
  prefix              = local.prefix
  tags                = local.common_tags
}

module "keyvault" {
  source              = "./modules/keyvault"
  resource_group_name = azurerm_resource_group.main.name
  location            = var.location
  prefix              = local.prefix
  tenant_id           = data.azurerm_client_config.current.tenant_id
  tags                = local.common_tags
}

module "databricks" {
  source              = "./modules/databricks"
  resource_group_name = azurerm_resource_group.main.name
  location            = var.location
  prefix              = local.prefix
  adls_account_name   = module.adls.storage_account_name
  keyvault_id         = module.keyvault.keyvault_id
  keyvault_uri        = module.keyvault.keyvault_uri
  tags                = local.common_tags
}

module "aks" {
  source              = "./modules/aks"
  resource_group_name = azurerm_resource_group.main.name
  location            = var.location
  prefix              = local.prefix
  tags                = local.common_tags
}

module "monitoring" {
  source              = "./modules/monitoring"
  resource_group_name = azurerm_resource_group.main.name
  location            = var.location
  prefix              = local.prefix
  databricks_workspace_id = module.databricks.workspace_id
  aks_cluster_id      = module.aks.cluster_id
  tags                = local.common_tags
}

data "azurerm_client_config" "current" {}
