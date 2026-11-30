module "network" {
  source           = "./modules/network"
  project          = var.project
  vpc_cidr         = var.vpc_cidr
  subnet_cidr      = var.subnet_cidr
  allowed_ssh_cidr = var.allowed_ssh_cidr
}

module "compute" {
  source         = "./modules/compute"
  project        = var.project
  instance_type  = var.instance_type
  instance_count = var.instance_count
  key_name       = var.key_name
  subnet_id      = module.network.subnet_id
  sg_id          = module.network.sg_id
}
