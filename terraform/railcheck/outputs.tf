output "public_ip" {
  description = "Elastic IP the app is reachable at"
  value       = aws_eip.app.public_ip
}

output "app_url" {
  description = "URL to check the site is up"
  value       = "http://${aws_eip.app.public_ip}"
}
