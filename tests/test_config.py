"""unit test ของการอ่านค่าตั้งค่าจาก env var"""

import pytest

from app.config import load_settings


def test_default_storage_is_sqlite(monkeypatch):
    monkeypatch.delenv("STORAGE", raising=False)
    monkeypatch.delenv("REDIS_URL", raising=False)
    settings = load_settings()
    assert settings.storage == "sqlite"
    assert settings.redis_url == "redis://localhost:6379/0"


def test_storage_redis_from_env(monkeypatch):
    monkeypatch.setenv("STORAGE", "Redis")  # ตัวพิมพ์ใหญ่เล็กไม่สำคัญ
    monkeypatch.setenv("REDIS_URL", "redis://redis:6379/0")
    settings = load_settings()
    assert settings.storage == "redis"
    assert settings.redis_url == "redis://redis:6379/0"


def test_unknown_storage_is_rejected(monkeypatch):
    monkeypatch.setenv("STORAGE", "mongodb")
    with pytest.raises(ValueError, match="STORAGE"):
        load_settings()
