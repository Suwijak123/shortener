"""test ของ RedisLinkRepository โดยใช้ fakeredis แทน Redis จริง

fakeredis จำลองคำสั่งของ Redis ไว้ในหน่วยความจำของ Python
จึงรัน test ได้ทุกเครื่องและใน CI โดยไม่ต้องเปิด Redis server หรือ Docker
"""

import fakeredis
import pytest
import redis
from fastapi.testclient import TestClient

from app.main import create_app
from app.repository import Link, RedisLinkRepository


def make_link(code="abc123", url="https://example.com"):
    return Link(code=code, url=url, clicks=0, created_at="2026-09-28T00:00:00+00:00")


@pytest.fixture
def server():
    """Redis server จำลอง: client หลายตัวที่ใช้ server เดียวกันเห็นข้อมูลชุดเดียวกัน"""
    return fakeredis.FakeServer()


@pytest.fixture
def rrepo(server):
    return RedisLinkRepository(fakeredis.FakeRedis(server=server, decode_responses=True))


def test_add_then_get_returns_same_link(rrepo):
    rrepo.add(make_link())
    assert rrepo.get("abc123") == make_link()


def test_link_is_stored_as_hash(rrepo):
    rrepo.add(make_link())
    assert rrepo.r.hgetall("link:abc123") == {
        "url": "https://example.com",
        "clicks": "0",
        "created_at": "2026-09-28T00:00:00+00:00",
    }


def test_get_unknown_code_returns_none(rrepo):
    assert rrepo.get("nope00") is None


def test_increment_clicks(rrepo):
    rrepo.add(make_link())
    rrepo.increment_clicks("abc123")
    rrepo.increment_clicks("abc123")
    assert rrepo.get("abc123").clicks == 2


def test_increment_unknown_code_does_not_create_key(rrepo):
    rrepo.increment_clicks("nope00")
    assert rrepo.r.exists("link:nope00") == 0


def test_duplicate_code_is_rejected(rrepo):
    rrepo.add(make_link())
    with pytest.raises(ValueError, match="มีอยู่แล้ว"):
        rrepo.add(make_link(url="https://other.example"))
    assert rrepo.get("abc123").url == "https://example.com"  # ของเดิมไม่ถูกเขียนทับ


def test_data_survives_new_repository_object(server):
    # ข้อมูลอยู่ใน Redis ไม่ได้อยู่ใน object ของแอป (เหมือนรีสตาร์ตแอปแล้วต่อ Redis ตัวเดิม)
    RedisLinkRepository(fakeredis.FakeRedis(server=server, decode_responses=True)).add(make_link())
    fresh = RedisLinkRepository(fakeredis.FakeRedis(server=server, decode_responses=True))
    assert fresh.get("abc123") is not None


def test_ping_ok(rrepo):
    rrepo.ping()  # ไม่โยน exception ถือว่าผ่าน


def test_ping_fails_when_redis_is_down(rrepo, server):
    server.connected = False  # จำลองว่า Redis ล่ม
    with pytest.raises(redis.ConnectionError):
        rrepo.ping()


def test_app_uses_redis_when_storage_is_redis(server, monkeypatch):
    # แทนที่การต่อ Redis จริงด้วย fakeredis แล้วตรวจว่าแอปเก็บลิงก์ลง Redis จริงๆ
    def fake_from_url(url, **kwargs):
        return fakeredis.FakeRedis(server=server, decode_responses=True)

    monkeypatch.setattr("app.main.redis.Redis.from_url", fake_from_url)
    monkeypatch.setenv("STORAGE", "redis")
    with TestClient(create_app()) as client:
        assert client.get("/healthz").status_code == 200
        code = client.post("/api/links", json={"url": "https://example.com"}).json()["code"]
    assert fakeredis.FakeRedis(server=server).exists(f"link:{code}") == 1


def test_healthz_503_when_redis_is_down(server, monkeypatch):
    monkeypatch.setattr(
        "app.main.redis.Redis.from_url",
        lambda url, **kwargs: fakeredis.FakeRedis(server=server, decode_responses=True),
    )
    monkeypatch.setenv("STORAGE", "redis")
    server.connected = False
    with TestClient(create_app()) as client:
        assert client.get("/healthz").status_code == 503
