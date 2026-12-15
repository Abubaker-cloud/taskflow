output "vpc_id" {
  description = "TaskFlow VPC ID"
  value       = aws_vpc.main.id
}

output "public_subnet_ids" {
  description = "Public subnet IDs"
  value = [
    aws_subnet.public_1.id,
    aws_subnet.public_2.id
  ]
}

output "availability_zones" {
  value = [
    aws_subnet.public_1.availability_zone,
    aws_subnet.public_2.availability_zone
  ]
}

output "ecr_repository_url" {
  description = "TaskFlow ECR repository URL"
  value       = aws_ecr_repository.taskflow.repository_url
}
