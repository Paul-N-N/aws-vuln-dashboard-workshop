import json
import os
import boto3

sns = boto3.client('sns')
TOPIC_ARN = os.environ['SNS_TOPIC_ARN']

# Self-hosted demo page runs on localhost/LAN origins, so browser calls need CORS.
CORS_HEADERS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'GET,OPTIONS,POST',
    'Content-Type': 'application/json',
}

def lambda_handler(event, context):
    try:
        body = json.loads(event.get('body', '{}'))
    except Exception:
        return {"statusCode": 400, "headers": CORS_HEADERS, "body": json.dumps({"error": "invalid JSON"})}

    event_type = body.get('event_type', 'unknown')
    sns.publish(
        TopicArn=TOPIC_ARN,
        Message=json.dumps(body),
        MessageAttributes={
            'event_type': {'DataType': 'String', 'StringValue': event_type}
        }
    )
    return {"statusCode": 200, "headers": CORS_HEADERS, "body": json.dumps({"status": "accepted", "event_type": event_type})}
