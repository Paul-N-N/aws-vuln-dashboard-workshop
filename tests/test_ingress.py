import json


def test_valid_event_publishes_to_sns_with_event_type_attribute(ingress_module):
    body = {'event_type': 'vuln', 'asset_id': 'asset-1', 'severity': 'high', 'title': 'OpenSSL CVE'}
    resp = ingress_module.lambda_handler({'body': json.dumps(body)}, None)

    assert resp['statusCode'] == 200
    assert resp['headers']['Access-Control-Allow-Origin'] == '*'
    assert json.loads(resp['body']) == {'status': 'accepted', 'event_type': 'vuln'}

    assert len(ingress_module._fake_sns.published) == 1
    call = ingress_module._fake_sns.published[0]
    assert call['TopicArn'] == ingress_module.TOPIC_ARN
    assert json.loads(call['Message']) == body
    assert call['MessageAttributes']['event_type'] == {'DataType': 'String', 'StringValue': 'vuln'}


def test_invalid_json_returns_400_and_publishes_nothing(ingress_module):
    resp = ingress_module.lambda_handler({'body': 'not-json{'}, None)
    assert resp['statusCode'] == 400
    assert json.loads(resp['body']) == {'error': 'invalid JSON'}
    assert ingress_module._fake_sns.published == []


def test_missing_event_type_defaults_to_unknown(ingress_module):
    resp = ingress_module.lambda_handler({'body': json.dumps({'asset_id': 'a'})}, None)
    assert resp['statusCode'] == 200
    call = ingress_module._fake_sns.published[0]
    assert call['MessageAttributes']['event_type']['StringValue'] == 'unknown'
