"""Mock agent: simulates consoles/agents pushing events directly to SQS.

Setup: pip install boto3, `aws configure` (or env credentials) for your
account, then replace <ACCOUNT_ID> below and run:
    python3 mock_agent.py
Ctrl-C to stop. Alternatively use the demo page's "Mock Agent Burst" button.
"""
import json
import random
import time
from datetime import datetime, timezone

import boto3

REGION = "us-east-2"  # <-- change to your region
ACCOUNT_ID = "<ACCOUNT_ID>"  # <-- replace with your AWS account ID

sqs = boto3.client("sqs", region_name=REGION)
QUEUE_URLS = {
    "vuln": f"https://sqs.{REGION}.amazonaws.com/{ACCOUNT_ID}/vuln-queue",
    "asset": f"https://sqs.{REGION}.amazonaws.com/{ACCOUNT_ID}/asset-queue",
    "exception": f"https://sqs.{REGION}.amazonaws.com/{ACCOUNT_ID}/exception-queue",
}

TITLES = [
    "OpenSSL CVE",
    "Apache Struts RCE",
    "Misconfigured S3",
    "Default Credentials",
    "Unpatched Windows",
]


def send_event(event_type):
    body = {
        "event_type": event_type,
        "asset_id": f"asset-{random.randint(1, 999)}",
        "severity": random.choice(["low", "medium", "high", "critical"]),
        "title": random.choice(TITLES),
        "source": "mock-agent",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    sqs.send_message(
        QueueUrl=QUEUE_URLS[event_type],
        MessageBody=json.dumps(body),
        MessageAttributes={
            "event_type": {"StringValue": event_type, "DataType": "String"}
        },
    )
    print(f"Sent {event_type}: {body['title']} ({body['asset_id']})")


if __name__ == "__main__":
    while True:
        send_event(random.choice(["vuln", "asset", "exception"]))
        time.sleep(2)
