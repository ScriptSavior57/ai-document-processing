output "endpoint" {
  value     = azurerm_cognitive_account.document_intel_account.endpoint
  sensitive = false
}

output "primary_access_key" {
  value     = azurerm_cognitive_account.document_intel_account.primary_access_key
  sensitive = true
}
