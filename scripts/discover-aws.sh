#!/bin/bash
# Discover the workshop resources in your account/region (read-only).
# Usage: ./scripts/discover-aws.sh [region]   (default: us-east-2)

export AWS_REGION="${1:-us-east-2}"
export AWS_DEFAULT_REGION="$AWS_REGION"

echo "=== IAM roles (workshop-*) ==="
aws iam list-roles --query 'Roles[?contains(RoleName, `workshop`)].{RoleName:RoleName,Arn:Arn}' --output table

echo ""
echo "=== SNS topics ==="
aws sns list-topics --query 'Topics[].TopicArn' --output table

echo ""
echo "=== SQS queues ==="
aws sqs list-queues --query 'QueueUrls[]' --output table

echo ""
echo "=== DynamoDB tables ==="
aws dynamodb list-tables --query 'TableNames[]' --output table

echo ""
echo "=== RDS instances ==="
aws rds describe-db-instances --query 'DBInstances[].{Identifier:DBInstanceIdentifier,Status:DBInstanceStatus,Engine:Engine,Class:DBInstanceClass,Endpoint:Endpoint.Address}' --output table

echo ""
echo "=== Lambda functions ==="
aws lambda list-functions --query 'Functions[].{Name:FunctionName,Runtime:Runtime,Handler:Handler}' --output table

echo ""
echo "=== API Gateway APIs ==="
aws apigateway get-rest-apis --query 'items[].{Name:name,Id:id}' --output table
