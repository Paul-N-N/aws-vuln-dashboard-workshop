"""Test harness: stub boto3 so Lambda handlers run locally with no AWS calls.

Each Lambda module creates its boto3 clients at import time, so we install a
fake `boto3` in sys.modules before loading the module by path, then let each
test replace module globals (sns/table/sqs) with recording fakes.
"""
import importlib.util
import os
import sys
import types
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LAMBDA_DIR = REPO_ROOT / 'lambda'

os.environ.setdefault('SNS_TOPIC_ARN', 'arn:aws:sns:us-east-2:123456789012:workshop-events')
os.environ.setdefault('TABLE_NAME', 'vuln-assets')


class FakeSNSClient:
    def __init__(self):
        self.published = []

    def publish(self, **kwargs):
        self.published.append(kwargs)
        return {'MessageId': 'fake-message-id'}


class FakeTable:
    def __init__(self):
        self.items_put = []
        self.scan_items = []

    def put_item(self, Item):
        self.items_put.append(Item)

    def scan(self, Limit=None):
        return {'Items': list(self.scan_items)}


class FakeDynamoResource:
    def __init__(self):
        self._table = FakeTable()

    def Table(self, name):
        return self._table


class FakeSQSClient:
    """Depths keyed by queue name; get_queue_url encodes the name in the URL."""

    def __init__(self):
        self.depths = {}

    def get_queue_url(self, QueueName):
        return {'QueueUrl': f'https://sqs.fake/{QueueName}'}

    def get_queue_attributes(self, QueueUrl, AttributeNames):
        name = QueueUrl.rsplit('/', 1)[-1]
        return {'Attributes': {'ApproximateNumberOfMessages': str(self.depths.get(name, 0))}}


def _install_fake_boto3():
    fake_sns = FakeSNSClient()
    fake_resource = FakeDynamoResource()
    fake_sqs = FakeSQSClient()
    module = types.ModuleType('boto3')
    module.client = lambda service, **kw: {'sns': fake_sns, 'sqs': fake_sqs}[service]
    module.resource = lambda service, **kw: fake_resource
    sys.modules['boto3'] = module
    return fake_sns, fake_resource, fake_sqs


_load_counter = [0]


def load_lambda(filename):
    """Load a lambda/<filename> module fresh, with fake boto3 pre-installed."""
    fake_sns, fake_resource, fake_sqs = _install_fake_boto3()
    _load_counter[0] += 1
    name = f'lambda_under_test_{_load_counter[0]}'
    spec = importlib.util.spec_from_file_location(name, LAMBDA_DIR / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module._fake_sns = fake_sns
    module._fake_table = fake_resource._table
    module._fake_sqs = fake_sqs
    return module


@pytest.fixture()
def ingress_module():
    return load_lambda('ingress.py')


@pytest.fixture()
def make_processor():
    def _make(filename):
        return load_lambda(filename)
    return _make


@pytest.fixture()
def read_module():
    return load_lambda('read.py')
