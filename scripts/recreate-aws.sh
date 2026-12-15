#!/bin/bash
# Create the workshop's core resources (IAM role, SNS, SQS, DynamoDB).
# Free-tier oriented: no paid services are provisioned by this script.
# Lambda functions, API Gateway and RDS are created via the Console
# click-paths documented per-service (see iam/, sns/, rds/, apigateway/).
#
# Usage: ./scripts/recreate-aws.sh [region]   (default: us-east-2)

set -e

export AWS_REGION="${1:-us-east-2}"
export AWS_DEFAULT_REGION="$AWS_REGION"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo "Creating IAM role workshop-lambda-role..."
cat > /tmp/lambda-trust.json << 'EOF'
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": { "Service": "lambda.amazonaws.com" },
    "Action": "sts:AssumeRole"
  }]
}
EOF

aws iam create-role \
  --role-name workshop-lambda-role \
  --assume-role-policy-document file:///tmp/lambda-trust.json \
  --description "Execution role for workshop Lambda functions" 2>/dev/null || echo "Role may already exist"

aws iam attach-role-policy \
  --role-name workshop-lambda-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole 2>/dev/null || true

echo "Next: add the inline policy from iam/lambda-inline-policy.json"
echo "      (replace 123456789012 with $ACCOUNT_ID), e.g.:"
echo "      aws iam put-role-policy --role-name workshop-lambda-role \\"
echo "        --policy-name workshop-lambda-inline --policy-document file://iam/lambda-inline-policy.json"

echo "Creating SNS topic workshop-events..."
aws sns create-topic --name workshop-events 2>/dev/null || echo "Topic may already exist"

echo "Creating SQS queues + DLQs..."
for q in vuln-queue-dlq asset-queue-dlq exception-queue-dlq; do
  aws sqs create-queue --queue-name "$q" 2>/dev/null || true
done

aws sqs create-queue --queue-name vuln-queue \
  --attributes RedrivePolicy="{\"deadLetterTargetArn\":\"arn:aws:sqs:$AWS_REGION:$ACCOUNT_ID:vuln-queue-dlq\",\"maxReceiveCount\":3}" 2>/dev/null || true

aws sqs create-queue --queue-name asset-queue \
  --attributes RedrivePolicy="{\"deadLetterTargetArn\":\"arn:aws:sqs:$AWS_REGION:$ACCOUNT_ID:asset-queue-dlq\",\"maxReceiveCount\":3}" 2>/dev/null || true

aws sqs create-queue --queue-name exception-queue \
  --attributes RedrivePolicy="{\"deadLetterTargetArn\":\"arn:aws:sqs:$AWS_REGION:$ACCOUNT_ID:exception-queue-dlq\",\"maxReceiveCount\":3}" 2>/dev/null || true

echo "Creating DynamoDB table vuln-assets..."
aws dynamodb create-table \
  --table-name vuln-assets \
  --attribute-definitions AttributeName=pk,AttributeType=S AttributeName=sk,AttributeType=S \
  --key-schema AttributeName=pk,KeyType=HASH AttributeName=sk,KeyType=RANGE \
  --provisioned-throughput ReadCapacityUnits=5,WriteCapacityUnits=5 \
  --table-class STANDARD 2>/dev/null || echo "Table may already exist"

echo "Done. Next: SNS subscriptions (sns/topic-details.md), Lambda functions"
echo "(lambda/), API Gateway (apigateway/), RDS (rds/) — see per-service docs."
