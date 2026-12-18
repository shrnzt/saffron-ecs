#!/usr/bin/env bash
# Creates the core AWS resources Saffron needs:
#   - DynamoDB table
#   - S3 bucket
#   - ECR repository
#   - CloudWatch log group for ECS
#
# Usage: ./setup_aws.sh [bucket-name] [ecr-repo-name]

set -euo pipefail

REGION="${AWS_REGION:-us-east-1}"
TABLE_NAME="${RECIPES_TABLE:-saffron-recipes}"
BUCKET_NAME="${1:-saffron-recipe-images}"
ECR_REPO="${2:-saffron}"
LOG_GROUP="/ecs/saffron"

echo "Region: $REGION"

echo "==> Creating DynamoDB table '$TABLE_NAME'..."
if aws dynamodb describe-table --table-name "$TABLE_NAME" --region "$REGION" >/dev/null 2>&1; then
  echo "    Table already exists, skipping."
else
  aws dynamodb create-table \
    --table-name "$TABLE_NAME" \
    --attribute-definitions AttributeName=id,AttributeType=S \
    --key-schema AttributeName=id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST \
    --region "$REGION"
  aws dynamodb wait table-exists --table-name "$TABLE_NAME" --region "$REGION"
  echo "    Table created."
fi

echo "==> Creating S3 bucket '$BUCKET_NAME'..."
if aws s3api head-bucket --bucket "$BUCKET_NAME" 2>/dev/null; then
  echo "    Bucket already exists, skipping."
else
  if [ "$REGION" = "us-east-1" ]; then
    aws s3api create-bucket --bucket "$BUCKET_NAME" --region "$REGION"
  else
    aws s3api create-bucket --bucket "$BUCKET_NAME" --region "$REGION" \
      --create-bucket-configuration LocationConstraint="$REGION"
  fi
  echo "    Bucket created."
fi

echo "==> Creating ECR repository '$ECR_REPO'..."
if aws ecr describe-repositories --repository-names "$ECR_REPO" --region "$REGION" >/dev/null 2>&1; then
  echo "    ECR repository already exists, skipping."
else
  aws ecr create-repository \
    --repository-name "$ECR_REPO" \
    --image-scanning-configuration scanOnPush=true \
    --region "$REGION" >/dev/null
  echo "    ECR repository created."
fi

echo "==> Creating CloudWatch log group '$LOG_GROUP'..."
if aws logs describe-log-groups --log-group-name-prefix "$LOG_GROUP" --region "$REGION" \
  --query "logGroups[?logGroupName=='$LOG_GROUP'].logGroupName" --output text | grep -q "^${LOG_GROUP}$"; then
  echo "    Log group already exists, skipping."
else
  aws logs create-log-group --log-group-name "$LOG_GROUP" --region "$REGION"
  echo "    Log group created."
fi

echo
echo "Done. Environment variables for ECS task definition:"
echo "  AWS_REGION=$REGION"
echo "  RECIPES_TABLE=$TABLE_NAME"
echo "  S3_BUCKET=$BUCKET_NAME"
