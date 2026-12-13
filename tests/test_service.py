"""unit test ของชั้น service: กฎทางธุรกิจ (ตรวจ URL, สร้างรหัส, นับคลิก)

ชั้น service ไม่รู้เรื่อง HTTP จึงเรียกฟังก์ชันตรงๆ ได้เลย ไม่ต้องเปิดเว็บเซิร์ฟเวอร์
"""

import pytest

# สี่ชื่อนี้ใช้ในข้อ 3-6: เมื่อเขียนเสร็จ ลบ noqa ท้ายสองบรรทัดล่างและคอมเมนต์บรรทัดนี้
from app.service import InvalidUrlError, LinkNotFoundError  # noqa: F401
from app.service.links import ALPHABET, CODE_LENGTH  # noqa: F401


# ตัวอย่างที่เขียนให้แล้ว: test เดียวรันกับข้อมูลหลายชุดด้วย parametrize
@pytest.mark.parametrize("url", ["http://example.com", "https://example.com/a?b=1"])
def test_create_accepts_http_and_https(service, url):
    link = service.create(url)  # Arrange + Act
    assert link.url == url  # Assert
    assert link.clicks == 0


# TODO 3: test_create_rejects_non_http_url
#   ใช้ parametrize กับ URL ที่ต้องถูกปฏิเสธอย่างน้อย 4 แบบ เช่น "", "example.com",
#   "ftp://example.com", "javascript:alert(1)"
#   แล้วตรวจว่าโยน InvalidUrlError ด้วย with pytest.raises(InvalidUrlError, match="..."):


# TODO 4: test_new_code_has_six_allowed_characters
#   รหัสที่ได้ต้องยาว CODE_LENGTH และทุกตัวอักษรต้องอยู่ใน ALPHABET


# TODO 5: test_follow_returns_url_and_counts_click
#   สร้างลิงก์ แล้วเรียก service.follow(code) สองครั้ง
#   ต้องได้ URL เดิมกลับมา และ service.get(code).clicks ต้องเป็น 2


# TODO 6: test_get_unknown_code_raises
#   service.get("nope00") ต้องโยน LinkNotFoundError
