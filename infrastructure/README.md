# Saffron – infrastructure

Scripts and templates for deploying Saffron to **AWS ECS (Fargate)** with **Amazon ECR**, **Amazon DynamoDB**, and **Amazon S3**.

## Files

- **`setup_aws.sh`** – creates the DynamoDB table (`saffron-recipes`), S3 bucket for photos, ECR repository (`saffron`), and CloudWatch log group (`/ecs/saffron`).
- **`task-definition.template.json`** – ECS Fargate task definition template passing all runtime configuration (`AWS_REGION`, `RECIPES_TABLE`, `S3_BUCKET`, `SECRET_KEY`, `PORT`) via environment variables.

## Deployment overview

1. Run `./setup_aws.sh <bucket-name> [ecr-repo]` to provision DynamoDB, S3, ECR, and logs.
2. Build the Docker image (`--platform linux/amd64`) from the repository root and push it to ECR.
3. Register the ECS task definition (using `LabRole` in Learner Lab) and create/update the ECS Fargate service (behind an Application Load Balancer or with a public IP).
