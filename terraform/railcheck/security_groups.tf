# One resource per rule (aws_vpc_security_group_ingress/egress_rule), not
# inline ingress {}/egress {} blocks on aws_security_group: the inline-block
# style forces the whole security group to be replaced whenever a single
# rule changes, and doesn't map 1:1 onto how AWS actually models SG rules
# under the hood. This is the AWS provider v5+ recommended pattern; the
# older inline style shows up in a lot of tutorials still, but it's dated,
# not wrong-looking (same caveat the doc gives for DynamoDB state locking).

resource "aws_security_group" "app" {
  name        = "${var.project_name}-app"
  description = "RailCheck app server: HTTP/HTTPS/SSH in, everything out"
  vpc_id      = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-app-sg"
  }
}

resource "aws_vpc_security_group_ingress_rule" "http" {
  security_group_id = aws_security_group.app.id
  description       = "HTTP"
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 80
  to_port           = 80
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "https" {
  security_group_id = aws_security_group.app.id
  description       = "HTTPS"
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "ssh" {
  security_group_id = aws_security_group.app.id
  description       = "SSH"
  cidr_ipv4         = var.ssh_allowed_cidr
  from_port         = 22
  to_port           = 22
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "all" {
  security_group_id = aws_security_group.app.id
  description       = "All outbound"
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}
