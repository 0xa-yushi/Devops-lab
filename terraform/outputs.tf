output "public_ips"  { value = module.compute.public_ips }
output "vpc_id"      { value = module.network.vpc_id }
output "ansible_inventory_hint" {
  value = [for ip in module.compute.public_ips : "ansible_host=${ip}"]
}
