"""integration test ของชั้น repository กับ SQLite จริง (ไฟล์ชั่วคราวจาก tmp_path)"""

import sqlite3

import pytest

from app.repository import Link, SQLiteLinkRepository


def make_link(code="abc123", url="https://example.com"):
    return Link(code=code, url=url, clicks=0, created_at="2026-09-28T00:00:00+00:00")


def test_add_then_get_returns_same_link(repo):
    repo.add(make_link())
    assert repo.get("abc123") == make_link()


def test_get_unknown_code_returns_none(repo):
    assert repo.get("nope00") is None


def test_increment_clicks(repo):
    repo.add(make_link())
    repo.increment_clicks("abc123")
    repo.increment_clicks("abc123")
    assert repo.get("abc123").clicks == 2


def test_duplicate_code_is_rejected(repo):
    repo.add(make_link())
    with pytest.raises(sqlite3.IntegrityError):
        repo.add(make_link(url="https://other.example"))


def test_data_survives_new_repository_object(tmp_path):
    # ข้อมูลอยู่ในไฟล์ ไม่ได้อยู่ในหน่วยความจำของ object
    path = str(tmp_path / "links.db")
    SQLiteLinkRepository(path).add(make_link())
    assert SQLiteLinkRepository(path).get("abc123") is not None


def test_ping_ok(repo):
    repo.ping()  # ไม่โยน exception ถือว่าผ่าน


def test_ping_fails_when_database_is_broken(repo, tmp_path):
    repo.path = str(tmp_path)  # ชี้ไปที่โฟลเดอร์แทนไฟล์ ทำให้เปิดฐานข้อมูลไม่ได้
    with pytest.raises(sqlite3.Error):
        repo.ping()
