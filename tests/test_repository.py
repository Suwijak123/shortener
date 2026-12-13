"""integration test ของชั้น repository กับ SQLite จริง (ไฟล์ชั่วคราวจาก tmp_path)"""

import sqlite3  # noqa: F401  (ใช้ในข้อ 9 ลบคอมเมนต์นี้เมื่อเขียนเสร็จ)

import pytest  # noqa: F401  (ใช้ในข้อ 9 ลบคอมเมนต์นี้เมื่อเขียนเสร็จ)

from app.repository import Link


def make_link(code="abc123", url="https://example.com"):
    return Link(code=code, url=url, clicks=0, created_at="2026-09-28T00:00:00+00:00")


# ตัวอย่างที่เขียนให้แล้ว: fixture repo ได้ไฟล์ฐานข้อมูลเปล่าใหม่ทุก test
def test_add_then_get_returns_same_link(repo):
    repo.add(make_link())
    assert repo.get("abc123") == make_link()


# TODO 7: test_get_unknown_code_returns_none
#   repo.get ของรหัสที่ไม่มีต้องคืน None


# TODO 8: test_increment_clicks
#   add ลิงก์ แล้ว increment_clicks สองครั้ง จำนวนคลิกต้องเป็น 2


# TODO 9: test_ping_fails_when_database_is_broken
#   เปลี่ยน repo.path ให้ชี้ไปที่ "โฟลเดอร์" str(tmp_path) แทนไฟล์
#   แล้วตรวจว่า repo.ping() โยน sqlite3.Error
