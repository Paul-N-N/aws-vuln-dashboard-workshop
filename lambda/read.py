"""Read API for the live demo page.

Routes (API Gateway REST, AWS_PROXY):
  GET /items?limit=N   -> recent DynamoDB items, newest first
  GET /status          -> SQS depths for the 3 main queues + their DLQs

Spec: docs/spec/0001-live-demo-read-api.md
Created under the $0 rule: Lambda free tier only, reuses workshop-lambda-role.
CORS: answers include Access-Control-Allow-Origin so the self-hosted
(localhost/LAN) demo page can call it from a browser.
"""
import json
import os
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])
sqs = boto3.client('sqs')

QUEUES = [
    ('vuln', 'vuln-queue'),
    ('asset', 'asset-queue'),
    ('exception', 'exception-queue'),
]

CORS_HEADERS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'GET,OPTIONS,POST',
    'Content-Type': 'application/json',
}


def _resp(status_code, payload):
    return {
        'statusCode': status_code,
        'headers': CORS_HEADERS,
        'body': json.dumps(payload),
    }


def _items(event):
    params = event.get('queryStringParameters') or {}
    try:
        limit = int(params.get('limit', 20))
    except (TypeError, ValueError):
        limit = 20
    limit = max(1, min(limit, 100))
    result = table.scan(Limit=limit)
    items = result.get('Items', [])
    items.sort(key=lambda i: i.get('created_at', ''), reverse=True)
    slim = [
        {
            'pk': i.get('pk'),
            'sk': i.get('sk'),
            'event_type': i.get('event_type'),
            'severity': i.get('severity'),
            'title': i.get('title'),
            'created_at': i.get('created_at'),
        }
        for i in items
    ]
    return _resp(200, {'items': slim, 'count': len(slim)})


def _queue_depth(queue_name):
    url = sqs.get_queue_url(QueueName=queue_name)['QueueUrl']
    attrs = sqs.get_queue_attributes(
        QueueUrl=url,
        AttributeNames=['ApproximateNumberOfMessages'],
    )['Attributes']
    return int(attrs.get('ApproximateNumberOfMessages', 0))


def _status():
    queues = {}
    for label, name in QUEUES:
        entry = {'queue': _queue_depth(name)}
        try:
            entry['dlq'] = _queue_depth(name + '-dlq')
        except Exception as exc:  # surface, don't hide, IAM/config problems
            entry['dlq_error'] = str(exc)
        queues[label] = entry
    return _resp(200, {'queues': queues})


def lambda_handler(event, context):
    path = event.get('path', '')
    if path.endswith('/items'):
        return _items(event)
    if path.endswith('/status'):
        return _status()
    return _resp(404, {'error': 'not found', 'path': path})
