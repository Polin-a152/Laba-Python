import json

import pytest
from fastapi.testclient import TestClient

from app import create_app


@pytest.fixture
def client():
    return TestClient(create_app())


def reserve(client, id='r1', sku='A', quantity=5):
    return client.post('/reservations', json=dict(id=id, sku=sku, quantity=quantity))


def state(client):
    response = client.get('/state')
    assert response.status_code == 200
    return response.json()


def test_scenario(client):
    assert state(client) == {'available': {'A': 5}, 'active_ids': []}
    response = reserve(client)
    assert response.status_code == 201
    assert response.json() == {'id': 'r1'}
    before = state(client)
    assert before == {'available': {'A': 0}, 'active_ids': ['r1']}
    response = reserve(client, 'r2', quantity=1)
    assert response.status_code == 409
    assert response.json() == {'detail': 'insufficient_stock'}
    assert state(client) == before
    response = client.delete('/reservations/r1')
    assert response.status_code == 204
    assert response.content == b''
    assert state(client) == {'available': {'A': 5}, 'active_ids': []}
    assert reserve(client, 'r2', quantity=1).status_code == 201
    assert state(client) == {'available': {'A': 4}, 'active_ids': ['r2']}


@pytest.mark.parametrize('sku,quantity,status,code', [
    ('B', 0, 404, 'unknown_sku'),
    ('A', 0, 422, 'invalid_quantity'),
    ('A', -1, 422, 'invalid_quantity'),
    ('A', 6, 409, 'insufficient_stock'),
])
def test_rejected(client, sku, quantity, status, code):
    before = state(client)
    response = reserve(client, sku=sku, quantity=quantity)
    assert response.status_code == status
    assert response.json() == {'detail': code}
    assert state(client) == before
    assert reserve(client, quantity=1).status_code == 201


def test_duplicate(client):
    assert reserve(client).status_code == 201
    for _ in range(2):
        before = state(client)
        response = reserve(client, sku='B', quantity=0)
        assert response.status_code == 409
        assert response.json() == {'detail': 'duplicate_id'}
        assert state(client) == before
        client.delete('/reservations/r1')


def test_not_active(client):
    before = state(client)
    response = client.delete('/reservations/r1')
    assert response.status_code == 404
    assert response.json() == {'detail': 'not_active'}
    assert state(client) == before


@pytest.mark.parametrize('body', [
    {'id': 'r1', 'sku': 'A'},
    {'id': '', 'sku': 'A', 'quantity': 1},
    {'id': 'r 1', 'sku': 'A', 'quantity': 1},
    {'id': 'r1', 'sku': 'A', 'quantity': 1.5},
])
def test_validation(client, body):
    before = state(client)
    response = client.post('/reservations', json=body)
    assert response.status_code == 422
    assert isinstance(response.json()['detail'], list)
    assert state(client) == before


def test_bad_json(client):
    before = state(client)
    response = client.post('/reservations', content='{', headers={'Content-Type': 'application/json'})
    assert response.status_code == 422
    assert isinstance(response.json()['detail'], list)
    assert state(client) == before


def test_config_and_sorting(tmp_path, monkeypatch):
    path = tmp_path / 'config.json'
    path.write_text(json.dumps({'stock': {'A': 8, 'B': 2}}))
    monkeypatch.setenv('APP_CONFIG', str(path))
    client = TestClient(create_app())
    assert state(client) == {'available': {'A': 8, 'B': 2}, 'active_ids': []}
    assert reserve(client, 'z', 'B', 1).status_code == 201
    assert reserve(client, 'a', 'A', 1).status_code == 201
    assert state(client) == {'available': {'A': 7, 'B': 1}, 'active_ids': ['a', 'z']}
