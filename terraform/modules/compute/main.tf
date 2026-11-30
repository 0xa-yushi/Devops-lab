variable "project"        { type = string }
variable "instance_type"  { type = string }
variable "instance_count" { type = number }
variable "key_name"       { type = string }
variable "subnet_id"      { type = string }
variable "sg_id"          { type = string }

data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }
}
resource "aws_instance" "node" {
  count                  = var.instance_count
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = var.instance_type
  key_name               = var.key_name
  subnet_id              = var.subnet_id
  vpc_security_group_ids = [var.sg_id]
  root_block_device {
    volume_size = 30
    encrypted   = true
  }
  tags = { Name = "${var.project}-node-${count.index}" }
}
output "public_ips" { value = aws_instance.node[*].public_ip }
