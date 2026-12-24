terraform {
  required_version = ">= 1.6, < 2"
  required_providers {
    hcloud = {
      source  = "hetznercloud/hcloud"
      version = "= 1.72.0"
    }
  }
}
variable "release" {
  type = string
  validation {
    condition     = can(regex("^[0-9a-f]{40}$", var.release))
    error_message = "Use the full Git commit SHA."
  }
}
variable "public_key" {
  type = string
  validation {
    condition     = startswith(trimspace(var.public_key), "ssh-ed25519 ")
    error_message = "Only an Ed25519 public key is accepted."
  }
}
variable "server_type" {
  type    = string
  default = "cx23"
}
variable "location" {
  type    = string
  default = "hel1"
}
resource "hcloud_ssh_key" "exam" {
  name       = "uptime-exam"
  public_key = trimspace(var.public_key)
}
resource "hcloud_firewall" "exam" {
  name = "uptime-exam"
  dynamic "rule" {
    for_each = toset(["22", "80", "443"])
    content {
      protocol   = "tcp"
      direction  = "in"
      port       = rule.value
      source_ips = ["0.0.0.0/0"]
    }
  }
}
resource "hcloud_server" "exam" {
  name         = "uptime-shop-exam"
  server_type  = var.server_type
  location     = var.location
  image        = "ubuntu-24.04"
  ssh_keys     = [hcloud_ssh_key.exam.id]
  firewall_ids = [hcloud_firewall.exam.id]
  backups      = false
  public_net {
    ipv4_enabled = true
    ipv6_enabled = false
  }
}
output "ipv4" {
  value = hcloud_server.exam.ipv4_address
}
output "release" {
  value = var.release
}
