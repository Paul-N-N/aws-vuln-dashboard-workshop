import json
import uuid

import pytest

FIXED_UUID = uuid.UUID('00000000-0000-0000-0000-000000000001')


def _record(body):
    return {'Records': [{'body': json.dumps(body)}]}


@pytest.mark.parametrize('filename,prefix', [
    ('vuln-processor.py', 'VULN#'),
    ('asset-processor.py', 'ASSET#'),
])
def test_processor_writes_item(make_processor, filename, prefix, monkeypatch):
    mod = make_processor(filename)
    monkeypatch.setattr(mod.uuid, 'uuid4', lambda: FIXED_UUID)

    body = {'event_type': 'vuln', 'asset_id': 'asset-9', 'severity': 'critical', 'title': 'T'}
    resp = mod.lambda_handler(_record(body), None)

    assert resp == {'statusCode': 200}
    assert len(mod._fake_table.items_put) == 1
    item = mod._fake_table.items_put[0]
    assert item['pk'] == f'{prefix}asset-9'
    assert item['sk'] == f'EVENT#{FIXED_UUID}'
    assert item['severity'] == 'critical'
    assert item['raw'] == body
    assert item['created_at'].endswith('+00:00')  # UTC ISO timestamp


def test_exception_processor_uses_exception_id_in_pk(make_processor, monkeypatch):
    mod = make_processor('exception-processor.py')
    monkeypatch.setattr(mod.uuid, 'uuid4', lambda: FIXED_UUID)

    body = {'event_type': 'exception', 'exception_id': 'exc-42', 'asset_id': 'asset-9'}
    mod.lambda_handler(_record(body), None)

    item = mod._fake_table.items_put[0]
    assert item['pk'] == 'EXCEPTION#exc-42'


def test_processor_handles_batch(make_processor, monkeypatch):
    mod = make_processor('vuln-processor.py')
    monkeypatch.setattr(mod.uuid, 'uuid4', lambda: FIXED_UUID)

    event = {'Records': [
        {'body': json.dumps({'asset_id': 'a1'})},
        {'body': json.dumps({'asset_id': 'a2'})},
    ]}
    mod.lambda_handler(event, None)
    assert [i['pk'] for i in mod._fake_table.items_put] == ['VULN#a1', 'VULN#a2']
