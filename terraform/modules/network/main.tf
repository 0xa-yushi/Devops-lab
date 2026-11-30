variable "project"          { type = string }
variable "vpc_cidr"         { type = string }
variable "subnet_cidr"      { type = string }
variable "allowed_ssh_cidr" { type = string }

resource "aws_vpc" "this" {
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
  tags                 = { Name = "${var.project}-vpc" }
}
resource "aws_internet_gateway" "gw" { vpc_id = aws_vpc.this.id }
resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.this.id
  cidr_block              = var.subnet_cidr
  map_public_ip_on_launch = true
  tags                    = { Name = "${var.project}-public" }
}
resource "aws_route_table" "rt" {
  vpc_id = aws_vpc.this.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.gw.id
  }
}
resource "aws_route_table_association" "a" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.rt.id
}
resource "aws_security_group" "k8s" {
  name   = "${var.project}-sg"
  vpc_id = aws_vpc.this.id
  dynamic "ingress" {
    for_each = { ssh = [22, var.allowed_ssh_cidr], api = [6443, var.allowed_ssh_cidr],
                 app = [30080, "0.0.0.0/0"], bluegreen = [30090, "0.0.0.0/0"] }
    content {
      from_port   = ingress.value[0]
      to_port     = ingress.value[0]
      protocol    = "tcp"
      cidr_blocks = [ingress.value[1]]
    }
  }
  ingress {
    description = "intra-cluster"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    self        = true
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
output "vpc_id"    { value = aws_vpc.this.id }
output "subnet_id" { value = aws_subnet.public.id }
output "sg_id"     { value = aws_security_group.k8s.id }
