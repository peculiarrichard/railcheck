terraform {
  required_version = ">= 1.12"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Bucket name is hardcoded, not a variable: backend blocks are evaluated
  # before any variables are resolved, so they can't reference var.* or
  # other resources. It matches terraform/bootstrap's output exactly.
  # use_lockfile (Terraform 1.10+) takes a plain S3 conditional-write lock
  # instead of the older DynamoDB lock table pattern.
  backend "s3" {
    bucket       = "railcheck-tfstate-654654339648"
    key          = "railcheck/terraform.tfstate"
    region       = "us-west-2"
    use_lockfile = true
  }
}

provider "aws" {
  region = var.region
}
