"""fixture ที่ใช้ร่วมกันในทุกไฟล์ test (pytest อ่านไฟล์นี้ให้อัตโนมัติ)

fixture คือ "ของที่เตรียมไว้ให้ test" เช่น ฐานข้อมูลเปล่า หรือ client สำหรับยิง HTTP
test ตัวไหนอยากได้ก็แค่ใส่ชื่อ fixture เป็นพารามิเตอร์ pytest จะสร้างให้ใหม่ทุก test
"""

import os

# app/main.py สร้างแอปตั้งแต่ตอน import (บรรทัด app = create_app())
# ตั้งค่าไว้ก่อน import เพื่อไม่ให้ test ไปสร้างไฟล์ links.db ในโฟลเดอร์โค้ด
os.environ["DATABASE_PATH"] = ":memory:"
os.environ["LOG_LEVEL"] = "WARNING"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402, F401  (ใช้ใน fixture client)

from app.main import create_app  # noqa: E402, F401  (ใช้ใน fixture client)
from app.repository import SQLiteLinkRepository  # noqa: E402
from app.service import LinkService  # noqa: E402

BASE_URL = "https://sho.rt"


@pytest.fixture
def repo(tmp_path):
    """repository ที่ใช้ไฟล์ SQLite ชั่วคราว (tmp_path) pytest ลบทิ้งให้เอง"""
    return SQLiteLinkRepository(str(tmp_path / "test.db"))


@pytest.fixture
def service(repo):
    """service ตัวจริงที่ต่อกับ repository ชั่วคราว"""
    return LinkService(repo, BASE_URL)


@pytest.fixture
def client(tmp_path, monkeypatch):
    """TestClient ยิง HTTP เข้าแอปได้โดยไม่ต้องเปิดพอร์ตจริง"""
    # TODO 1: ใช้ monkeypatch.setenv ตั้ง DATABASE_PATH ให้ชี้ไปที่ไฟล์ใน tmp_path
    #         และตั้ง BASE_URL เป็นค่าคงที่ BASE_URL ข้างบน
    # TODO 2: สร้างแอปใหม่ด้วย create_app() แล้วครอบด้วย TestClient(...)
    #         ใช้ with ... as c: แล้ว yield c เพื่อให้ปิดแอปเรียบร้อยเมื่อจบ test
    # ระหว่างที่ยังไม่ได้ทำ test ที่ใช้ client จะถูกข้าม (skipped) ลบบรรทัดนี้เมื่อทำเสร็จ
    pytest.skip("TODO: fixture client ยังไม่เสร็จ")
