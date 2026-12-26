# คำสั่งลัดของโปรเจกต์ ใช้ใน WSL:  make install / run / lint / test / clean และ make image / up / down / logs (Docker)
# ค่าใน .env (ถ้ามี) จะถูกอ่านและส่งต่อเป็น env var ให้แอป

VENV ?= .venv
HOST ?= 127.0.0.1
PORT ?= 8000

-include .env
export

.PHONY: install run test lint format clean

install:  ## สร้าง venv และติดตั้ง dependency ของแอป + เครื่องมือทดสอบ
	python3 -m venv $(VENV)
	$(VENV)/bin/pip install -r requirements-dev.txt

run:  ## รันแอป (log เป็น JSON ออก stdout)
	@$(VENV)/bin/uvicorn app.main:app --host $(HOST) --port $(PORT) --no-access-log

test:  ## รัน pytest พร้อมวัด coverage (ต่ำกว่า 80% ถือว่าล้ม ตั้งไว้ใน pyproject.toml)
	$(VENV)/bin/pytest

lint:  ## ตรวจโค้ดด้วย ruff: กฎการเขียน + รูปแบบการจัดหน้า (ไม่แก้ไฟล์)
	$(VENV)/bin/ruff check .
	$(VENV)/bin/ruff format --check .

format:  ## ให้ ruff จัดรูปแบบโค้ดและแก้ปัญหาที่แก้อัตโนมัติได้
	$(VENV)/bin/ruff check --fix .
	$(VENV)/bin/ruff format .

clean:  ## ลบ venv, cache, ไฟล์ coverage และไฟล์ฐานข้อมูล
	rm -rf $(VENV) .pytest_cache .ruff_cache .coverage htmlcov
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	rm -f *.db

# ---------- บทที่ 4: คอนเทนเนอร์ ----------
.PHONY: image up down logs

image:  ## build image ของแอปด้วย Dockerfile
	docker build -t shortener:ch04 .

up:  ## รันแอป + Redis ด้วย docker compose (build image ใหม่ถ้าโค้ดเปลี่ยน)
	docker compose up -d --build

down:  ## หยุดและลบ container (ข้อมูลใน volume ยังอยู่ ถ้าจะลบข้อมูลด้วยใช้ docker compose down -v)
	docker compose down

logs:  ## ดู log ของแอปแบบต่อเนื่อง (Ctrl+C เพื่อออก)
	docker compose logs -f app
