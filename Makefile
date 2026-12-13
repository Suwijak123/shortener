# คำสั่งลัดของโปรเจกต์ ใช้ใน WSL:  make install / make run / make lint / make test / make clean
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

test:  ## TODO: รัน pytest พร้อมวัด coverage
	@# TODO: แทนบรรทัด echo ด้านล่างด้วยคำสั่งรัน pytest จาก $(VENV)/bin
	@echo "TODO: ยังไม่ได้เขียนคำสั่ง make test"

lint:  ## TODO: ตรวจโค้ดด้วย ruff โดยไม่แก้ไฟล์ (สองคำสั่ง)
	@# TODO: คำสั่งที่ 1 ตรวจกฎการเขียน (ruff check)
	@# TODO: คำสั่งที่ 2 ตรวจรูปแบบการจัดหน้าแบบไม่แก้ไฟล์ (ruff format --check)
	@echo "TODO: ยังไม่ได้เขียนคำสั่ง make lint"

format:  ## ให้ ruff จัดรูปแบบโค้ดและแก้ปัญหาที่แก้อัตโนมัติได้
	$(VENV)/bin/ruff check --fix .
	$(VENV)/bin/ruff format .

clean:  ## ลบ venv, cache, ไฟล์ coverage และไฟล์ฐานข้อมูล
	rm -rf $(VENV) .pytest_cache .ruff_cache .coverage htmlcov
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	rm -f *.db
