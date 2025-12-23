# FinSight Analytics - Terraform Infrastructure

# Main configuration for AWS deployment

terraform {
  required_version = ">= 1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Backend configuration for state management
  # Uncomment for production use
  # backend "s3" {
  #   bucket         = "finsight-terraform-state"
  #   key            = "infrastructure/terraform.tfstate"
  #   region         = "us-east-1"
  #   dynamodb_table = "finsight-terraform-lock"
  #   encrypt        = true
  # }
}

# AWS Provider configuration
provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "finsight-analytics"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}

# Variables
variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }
}

variable "app_name" {
  description = "Application name"
  type        = string
  default     = "finsight"
}

# Local values
locals {
  name_prefix = "${var.app_name}-${var.environment}"
}

# ===== VPC Module =====
# module "vpc" {
#   source = "./modules/vpc"
#
#   name_prefix = local.name_prefix
#   environment = var.environment
# }

# ===== RDS Module =====
# module "rds" {
#   source = "./modules/rds"
#
#   name_prefix = local.name_prefix
#   environment = var.environment
#   vpc_id      = module.vpc.vpc_id
#   subnet_ids  = module.vpc.private_subnet_ids
# }

# ===== ECS Module =====
# module "ecs" {
#   source = "./modules/ecs"
#
#   name_prefix = local.name_prefix
#   environment = var.environment
#   vpc_id      = module.vpc.vpc_id
#   subnet_ids  = module.vpc.private_subnet_ids
# }

# Outputs
output "environment" {
  description = "Current environment"
  value       = var.environment
}

output "region" {
  description = "AWS region"
  value       = var.aws_region
}
