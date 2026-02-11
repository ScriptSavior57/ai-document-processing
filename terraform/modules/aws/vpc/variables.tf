# Version: 2025/6/11 (slack from wakabayashi)
variable "customer_ip_addresses" {
  description = "IP address from which the customer accesses"
  type        = list(string)
  default = [
    "208.127.32.105/32",
    "208.127.32.102/32",
    "114.141.125.111/32",
    "165.85.1.206/32",
    "114.141.125.114/32",
    "165.85.1.22/32",
    "114.141.125.9/32",
    "114.141.126.65/32",
    "114.141.126.66/32",
    "114.141.126.69/32",
    "114.141.126.70/32",
    "165.85.1.205/32",
    "165.85.1.23/32",
    "66.159.193.110/32",
    "66.159.193.14/32",
    "114.141.120.42/32",
    "114.141.120.43/32",
    "114.141.127.96/32",
    "114.141.127.97/32",
    "66.159.193.112/32"
  ]
}

variable "developper_ip_addresses" {
  description = "IP address from which the developer accesses"
  type        = list(string)
  default = [
    "0.0.0.0/0",  # TODO: Set with your organization's IP addresses
  ]
}

# value from tfvars
variable "environment" {}
variable "is_allow_global_access" {}
