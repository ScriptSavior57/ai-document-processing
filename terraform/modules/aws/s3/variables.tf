variable "pdf_bucket_name" {
  type    = string
  default = "app-project-pdf-files"
}

variable "inference_result_jsons_bucket_name" {
  type    = string
  default = "app-project-inference-result-jsons"
}

variable "extracted_models_jsons_bucket_name" {
  type    = string
  default = "app-project-extracted-model-jsons"
}

# from tfvars
variable environment {}