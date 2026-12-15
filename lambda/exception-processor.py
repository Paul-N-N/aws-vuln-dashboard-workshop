import json
import boto3
import os
import uuid
from datetime import datetime, timezone

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['TABLE_NAME'])

def lambda_handler(event, context):
    for record in event['Records']:
        body = json.loads(record['body'])
        table.put_item(Item={
            'pk': f"EXCEPTION#{body.get('exception_id', str(uuid.uuid4()))}",
            'sk': f"EVENT#{uuid.uuid4()}",
            'event_type': body.get('event_type'),
            'severity': body.get('severity'),
            'title': body.get('title'),
            'created_at': datetime.now(timezone.utc).isoformat(),
            'raw': body
        })
    return {"statusCode": 200}
