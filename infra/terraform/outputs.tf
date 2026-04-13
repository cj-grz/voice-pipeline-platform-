output "instance_public_ip" {
  description = "Public IP address of the application server"
  value       = aws_eip.app.public_ip
}

output "instance_id" {
  description = "EC2 instance ID"
  value       = aws_instance.app.id
}

output "rds_endpoint" {
  description = "RDS instance endpoint"
  value       = aws_db_instance.main.address
}

output "rds_port" {
  description = "RDS instance port"
  value       = aws_db_instance.main.port
}

output "ssh_command" {
  description = "SSH command to connect to the application server"
  value       = "ssh -i ~/.ssh/${var.key_pair_name}.pem ec2-user@${aws_eip.app.public_ip}"
}

output "dashboard_url" {
  description = "React dashboard URL"
  value       = "http://${aws_eip.app.public_ip}:3000"
}

output "grafana_url" {
  description = "Grafana dashboard URL"
  value       = "http://${aws_eip.app.public_ip}:3001"
}

output "api_url" {
  description = "Call processor API URL"
  value       = "http://${aws_eip.app.public_ip}:8000"
}

output "prometheus_url" {
  description = "Prometheus metrics URL"
  value       = "http://${aws_eip.app.public_ip}:9090"
}

output "cloudwatch_log_group" {
  description = "CloudWatch log group name"
  value       = aws_cloudwatch_log_group.app.name
}
