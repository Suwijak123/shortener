"""unit test ของชั้น service: กฎทางธุรกิจ (ตรวจ URL, สร้างรหัส, นับคลิก)

ชั้น service ไม่รู้เรื่อง HTTP จึงเรียกฟังก์ชันตรงๆ ได้เลย ไม่ต้องเปิดเว็บเซิร์ฟเวอร์
"""

import pytest

from app.repository import Link
from app.service import InvalidUrlError, LinkNotFoundError
from app.service.links import ALPHABET, CODE_LENGTH


@pytest.mark.parametrize("url", ["http://example.com", "https://example.com/a?b=1"])
def test_create_accepts_http_and_https(service, url):
    link = service.create(url)
    assert link.url == url
    assert link.clicks == 0


@pytest.mark.parametrize(
    "url",
    ["", "example.com", "ftp://example.com", "javascript:alert(1)", "http:/example.com"],
)
def test_create_rejects_non_http_url(service, url):
    with pytest.raises(InvalidUrlError, match="http:// หรือ https://"):
        service.create(url)


def test_new_code_has_six_allowed_characters(service):
    code = service.create("https://example.com").code
    assert len(code) == CODE_LENGTH
    assert all(ch in ALPHABET for ch in code)


def test_codes_are_different(service):
    codes = {service.create("https://example.com").code for _ in range(50)}
    assert len(codes) == 50


def test_new_code_retries_when_code_is_taken(service, monkeypatch):
    # บังคับให้สุ่มได้ "aaaaaa" ก่อน ซึ่งมีในฐานข้อมูลแล้ว จึงต้องสุ่มใหม่ได้ "bbbbbb"
    service.repo.add(Link("aaaaaa", "https://old.example", 0, "2026-01-01T00:00:00"))
    letters = iter("a" * CODE_LENGTH + "b" * CODE_LENGTH)
    monkeypatch.setattr("app.service.links.secrets.choice", lambda _: next(letters))
    assert service.create("https://new.example").code == "bbbbbb"


def test_short_url_joins_base_url_and_code(service):
    assert service.short_url("abc123") == "https://sho.rt/abc123"


def test_follow_returns_url_and_counts_click(service):
    link = service.create("https://example.com/x")
    assert service.follow(link.code) == "https://example.com/x"
    service.follow(link.code)
    assert service.get(link.code).clicks == 2


def test_get_unknown_code_raises(service):
    with pytest.raises(LinkNotFoundError):
        service.get("nope00")
