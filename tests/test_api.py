"""API test: ยิง HTTP ผ่าน TestClient แล้วตรวจ status code และ JSON ที่ตอบกลับ"""


def create(client, url="https://example.com/hello"):
    return client.post("/api/links", json={"url": url})


# ตัวอย่างที่เขียนให้แล้ว (จะถูกข้ามจนกว่า fixture client ใน conftest.py จะเสร็จ)
def test_healthz_ok(client):
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "database": "ok"}


def test_create_link(client):
    res = client.post("/api/links", json={"url": "https://example.com/hello"})
    assert res.status_code == 201
    data = res.json()
    assert len(data["code"]) == 6
    assert data["short_url"] == f"https://sho.rt/{data['code']}"


def test_create_rejects_bad_url_with_422(client):
    res = client.post("/api/links", json={"url": "javascript:alert(1)"})
    assert res.status_code == 422
    assert isinstance(res.json()["detail"], str)
    assert len(res.json()["detail"].strip()) > 0


def test_redirect_307_and_count_click(client):
    url = "https://example.com/target"
    created = create(client, url)
    assert created.status_code == 201
    code = created.json()["code"]

    res = client.get(f"/{code}", follow_redirects=False)
    assert res.status_code == 307
    assert res.headers["location"] == url

    detail = client.get(f"/api/links/{code}")
    assert detail.status_code == 200
    assert detail.json()["clicks"] == 1


def test_unknown_code_is_404(client):
    assert client.get("/api/links/nope00").status_code == 404
    assert client.get("/nope00", follow_redirects=False).status_code == 404


def test_healthz_503_when_database_is_broken(client, tmp_path):
    client.app.state.service.repo.path = str(tmp_path)
    res = client.get("/healthz")
    assert res.status_code == 503
