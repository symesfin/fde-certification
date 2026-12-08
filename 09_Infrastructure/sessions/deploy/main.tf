# The things that exist AROUND your app. Cloud-specific by nature --
# this is Azure; AWS and GCP have the same three concepts with other names.

variable "app_name"    { default = "fde-app" }
variable "image_tag"   { }                     # no default: forces a choice

resource "azurerm_container_registry" "acr" {
  name                = "${var.app_name}registry"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  sku                 = "Standard"
}

resource "azurerm_key_vault_secret" "llm_key" {
  name         = "llm-api-key"
  value        = var.llm_api_key        # from a variable, never committed
  key_vault_id = azurerm_key_vault.kv.id
}

resource "azurerm_kubernetes_cluster" "aks" {
  name                = "${var.app_name}-aks"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  dns_prefix          = var.app_name

  default_node_pool {
    name       = "default"
    node_count = 2
    vm_size    = "Standard_D2s_v3"
  }

  identity { type = "SystemAssigned" }   # how the cluster proves who it is
}
