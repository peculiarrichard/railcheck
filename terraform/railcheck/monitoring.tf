# CloudWatch alarms need an SNS topic to notify — unlike aws_budgets_budget,
# which takes a raw email address directly, aws_cloudwatch_metric_alarm only
# accepts an ARN (an SNS topic, here) in its actions list.

resource "aws_sns_topic" "alerts" {
  name = "${var.project_name}-alerts"
}

resource "aws_sns_topic_subscription" "alerts_email" {
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}

# StatusCheckFailed is the combined system + instance status check AWS runs
# automatically every minute — it catches both "the instance itself is
# unresponsive" and "the underlying host has a problem," without needing
# anything installed on the instance to report it.
resource "aws_cloudwatch_metric_alarm" "instance_status" {
  alarm_name          = "${var.project_name}-instance-status-check-failed"
  alarm_description   = "EC2 status check failed for the RailCheck app instance"
  namespace           = "AWS/EC2"
  metric_name         = "StatusCheckFailed"
  dimensions          = { InstanceId = aws_instance.app.id }
  statistic           = "Maximum"
  period              = 300
  evaluation_periods  = 2
  threshold           = 0
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "breaching"

  alarm_actions = [aws_sns_topic.alerts.arn]
  ok_actions    = [aws_sns_topic.alerts.arn]
}
