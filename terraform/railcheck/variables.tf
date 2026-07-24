variable "region" {
  type        = string
  description = "AWS region for all RailCheck resources"
  default     = "us-west-2"
}

variable "project_name" {
  type        = string
  description = "Prefix used to name/tag every resource this config creates"
  default     = "railcheck"
}

variable "instance_type" {
  type        = string
  description = "EC2 instance type for the app server"
  default     = "t3.micro"
}

variable "key_pair_name" {
  type        = string
  description = "Name of the pre-existing EC2 key pair to attach for SSH access"
  default     = "railcheck-key-pair"
}

variable "ssh_allowed_cidr" {
  type        = string
  description = "CIDR allowed to reach port 22. The doc's v1 architecture keeps this open; narrow it to your own IP/32 if you want SSH locked down further."
  default     = "0.0.0.0/0"
}

variable "repo_url" {
  type        = string
  description = "Public GitHub repo the instance clones at boot to get the app code"
  default     = "https://github.com/peculiarrichard/railcheck.git"
}

variable "alert_email" {
  type        = string
  description = "Email address subscribed to the instance health alarm (SNS). AWS sends a confirmation email that must be clicked before alerts actually deliver."
}
