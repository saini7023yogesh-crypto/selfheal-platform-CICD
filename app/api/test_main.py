import pytest
from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app)


class FakeRedis:
    def __init__(self):
        self.queue = []

    def lpush(self, key, value):
        self.queue.append((key, value))


@pytest.fixture(autouse=True)
def fake_redis(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(main, "r", fake)
    return fake


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_products():
    r = client.get("/products")
    assert r.status_code == 200
    assert len(r.json()) == 5


def test_order_ok():
    r = client.post("/orders", json={"product_id": 1, "quantity": 2})
    assert r.status_code == 200
    assert r.json()["total"] == 500


def test_order_product_not_found():
    r = client.post("/orders", json={"product_id": 99, "quantity": 1})
    assert r.status_code == 404


def test_order_bad_quantity():
    r = client.post("/orders", json={"product_id": 1, "quantity": 0})
    assert r.status_code == 422

def test_order_goes_to_queue(fake_redis):
    r = client.post("/orders", json={"product_id": 1, "quantity": 2})
    assert r.json()["status"] == "queued"
    assert len(fake_redis.queue) == 1
    assert fake_redis.queue[0][0] == "orders"    