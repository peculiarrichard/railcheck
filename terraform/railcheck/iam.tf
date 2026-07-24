# Deliberately empty beyond the trust policy: the app has no AWS API calls
# in its v1 form (it's a self-contained Docker Compose stack, no S3/SQS/
# Secrets Manager/etc). Least-privilege scoping means starting from zero
# permissions and adding exactly what's needed when something needs it —
# not reaching for AdministratorAccess "because the role has to have
# something." See docs/notes/05-iam-instance-role.md.

data "aws_iam_policy_document" "ec2_trust" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "app_instance" {
  name               = "${var.project_name}-instance-role"
  assume_role_policy = data.aws_iam_policy_document.ec2_trust.json
}

resource "aws_iam_instance_profile" "app_instance" {
  name = "${var.project_name}-instance-profile"
  role = aws_iam_role.app_instance.name
}
