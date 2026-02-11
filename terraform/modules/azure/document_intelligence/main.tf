# リソースグループの作成
resource "azurerm_resource_group" "azure_rg" {
  name     = "docuemnt-intelligence-group"
  location = "Japan East"
}

# Document Intelligence (Form Recognizer) のリソース作成
resource "azurerm_cognitive_account" "document_intel_account" {
  name                = "document-intelligence"
  location            = azurerm_resource_group.azure_rg.location
  resource_group_name = azurerm_resource_group.azure_rg.name
  kind                = "FormRecognizer"  # Document Intelligence のリソースタイプ
  sku_name            = var.is_use_azure_ai_free_plan == true ? "F0" : "S0"
}
