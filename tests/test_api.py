"""API test: ยิง HTTP ผ่าน TestClient แล้วตรวจ status code และ JSON ที่ตอบกลับ"""


def create(client, url="https://example.com/hello"):
    return client.post("/api/links", json={"url": url})


# ตัวอย่างที่เขียนให้แล้ว (จะถูกข้ามจนกว่า fixture client ใน conftest.py จะเสร็จ)
def test_healthz_ok(client):
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "database": "ok"}


# TODO 10: test_create_link
#   POST /api/links ด้วย URL ถูกต้อง ต้องได้ 201, code ยาว 6 ตัว
#   และ short_url เท่ากับ f"https://sho.rt/{code}"


# TODO 11: test_create_rejects_bad_url_with_422
#   URL "javascript:alert(1)" ต้องได้ 422 และ detail มีข้อความภาษาไทยอธิบายสาเหตุ


# TODO 12: test_redirect_307_and_count_click
#   สร้างลิงก์ แล้ว GET /{code} ด้วย follow_redirects=False
#   ต้องได้ 307, header location เป็น URL เดิม และ clicks ใน GET /api/links/{code} เป็น 1


# TODO 13: test_unknown_code_is_404
#   GET /api/links/nope00 และ GET /nope00 ต้องได้ 404 ทั้งคู่


# TODO 14: test_healthz_503_when_database_is_broken
#   เปลี่ยน client.app.state.service.repo.path เป็น str(tmp_path) แล้ว /healthz ต้องตอบ 503
