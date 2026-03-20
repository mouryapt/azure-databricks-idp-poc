resource "azurerm_databricks_workspace" "this" {
  name                = "dbw-${var.prefix}"
  resource_group_name = var.resource_group_name
  location            = var.location
  sku                 = "premium"

  custom_parameters {
    no_public_ip             = true
    virtual_network_id       = azurerm_virtual_network.dbx.id
    public_subnet_name       = azurerm_subnet.public.name
    private_subnet_name      = azurerm_subnet.private.name
    public_subnet_network_security_group_association_id  = azurerm_subnet_network_security_group_association.public.id
    private_subnet_network_security_group_association_id = azurerm_subnet_network_security_group_association.private.id
  }

  tags = var.tags
}

resource "azurerm_virtual_network" "dbx" {
  name                = "vnet-${var.prefix}-dbx"
  resource_group_name = var.resource_group_name
  location            = var.location
  address_space       = ["10.10.0.0/16"]
  tags                = var.tags
}

resource "azurerm_subnet" "public" {
  name                 = "snet-dbx-public"
  resource_group_name  = var.resource_group_name
  virtual_network_name = azurerm_virtual_network.dbx.name
  address_prefixes     = ["10.10.1.0/24"]

  delegation {
    name = "databricks-del"
    service_delegation {
      name    = "Microsoft.Databricks/workspaces"
      actions = ["Microsoft.Network/virtualNetworks/subnets/join/action", "Microsoft.Network/virtualNetworks/subnets/prepareNetworkPolicies/action", "Microsoft.Network/virtualNetworks/subnets/unprepareNetworkPolicies/action"]
    }
  }
}

resource "azurerm_subnet" "private" {
  name                 = "snet-dbx-private"
  resource_group_name  = var.resource_group_name
  virtual_network_name = azurerm_virtual_network.dbx.name
  address_prefixes     = ["10.10.2.0/24"]

  delegation {
    name = "databricks-del"
    service_delegation {
      name    = "Microsoft.Databricks/workspaces"
      actions = ["Microsoft.Network/virtualNetworks/subnets/join/action", "Microsoft.Network/virtualNetworks/subnets/prepareNetworkPolicies/action", "Microsoft.Network/virtualNetworks/subnets/unprepareNetworkPolicies/action"]
    }
  }
}

resource "azurerm_network_security_group" "dbx" {
  name                = "nsg-${var.prefix}-dbx"
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}

resource "azurerm_subnet_network_security_group_association" "public" {
  subnet_id                 = azurerm_subnet.public.id
  network_security_group_id = azurerm_network_security_group.dbx.id
}

resource "azurerm_subnet_network_security_group_association" "private" {
  subnet_id                 = azurerm_subnet.private.id
  network_security_group_id = azurerm_network_security_group.dbx.id
}

# Unity Catalog Metastore assignment
resource "databricks_metastore_assignment" "this" {
  metastore_id = var.unity_catalog_metastore_id
  workspace_id = azurerm_databricks_workspace.this.workspace_id
}

# Cluster policy — standard data engineering cluster
resource "databricks_cluster_policy" "data_engineering" {
  name = "data-engineering-policy"
  definition = jsonencode({
    "spark_version" : {
      "type" : "fixed",
      "value" : "13.3.x-scala2.12"
    },
    "node_type_id" : {
      "type" : "allowlist",
      "values" : ["Standard_DS3_v2", "Standard_DS4_v2"]
    },
    "autotermination_minutes" : {
      "type" : "fixed",
      "value" : 60
    },
    "enable_elastic_disk" : {
      "type" : "fixed",
      "value" : true
    },
    "azure_attributes.availability" : {
      "type" : "fixed",
      "value" : "SPOT_WITH_FALLBACK_AZURE"
    }
  })
}

# Databricks secret scope backed by Key Vault
resource "databricks_secret_scope" "keyvault" {
  name = "keyvault-scope"
  keyvault_metadata {
    resource_id = var.keyvault_id
    dns_name    = var.keyvault_uri
  }
}
