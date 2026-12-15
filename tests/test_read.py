import json


def test_items_returns_newest_first_and_slims_fields(read_module):
    read_module._fake_table.scan_items = [
        {'pk': 'VULN#a1', 'sk': 'EVENT#1', 'event_type': 'vuln', 'severity': 'low',
         'title': 'old', 'created_at': '2026-12-14T10:00:00+00:00', 'raw': {'secret': 'x'}},
        {'pk': 'VULN#a2', 'sk': 'EVENT#2', 'event_type': 'vuln', 'severity': 'high',
         'title': 'new', 'created_at': '2026-12-14T11:00:00+00:00', 'raw': {'secret': 'y'}},
    ]
    resp = read_module.lambda_handler({'path': '/items', 'queryStringParameters': {}}, None)

    assert resp['statusCode'] == 200
    assert resp['headers']['Access-Control-Allow-Origin'] == '*'
    payload = json.loads(resp['body'])
    assert payload['count'] == 2
    assert [i['title'] for i in payload['items']] == ['new', 'old']
    assert 'raw' not in payload['items'][0]


def test_items_limit_clamped(read_module):
    resp = read_module.lambda_handler(
        {'path': '/items', 'queryStringParameters': {'limit': '5000'}}, None)
    assert resp['statusCode'] == 200  # clamped to 100 internally, no error

    resp = read_module.lambda_handler(
        {'path': '/items', 'queryStringParameters': {'limit': 'not-a-number'}}, None)
    assert resp['statusCode'] == 200  # falls back to default 20


def test_status_reports_main_and_dlq_depths(read_module):
    read_module._fake_sqs.depths = {
        'vuln-queue': 3, 'vuln-queue-dlq': 1,
        'asset-queue': 0, 'asset-queue-dlq': 0,
        'exception-queue': 2, 'exception-queue-dlq': 0,
    }
    resp = read_module.lambda_handler({'path': '/status'}, None)

    payload = json.loads(resp['body'])
    assert payload['queues']['vuln'] == {'queue': 3, 'dlq': 1}
    assert payload['queues']['asset'] == {'queue': 0, 'dlq': 0}
    assert payload['queues']['exception']['queue'] == 2


def test_unknown_path_404(read_module):
    resp = read_module.lambda_handler({'path': '/nope'}, None)
    assert resp['statusCode'] == 404
