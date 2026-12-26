# Dockerfile รุ่นแรกของแอปลิงก์สั้น: ใช้งานได้ แต่ยังไม่ดีพอสำหรับ production
# ลอง build และดูขนาดก่อน:  docker build -t shortener:start . && docker image ls shortener
#
# TODO 7: เปลี่ยนเป็น multi-stage (ดูใบงาน)
#   - stage แรก "builder": สร้าง venv ที่ /opt/venv แล้ว pip install --no-cache-dir -r requirements.txt
#   - stage ที่สอง: FROM python:3.12-slim อีกครั้ง แล้ว COPY --from=builder /opt/venv /opt/venv
#     คัดลอกเฉพาะโฟลเดอร์ app/ (ไม่ต้องเอา tests/ หรือ .venv ของเครื่องเข้า image)
# TODO 8: สร้าง user ธรรมดา (เช่น useradd --uid 10001 app) แล้วใช้คำสั่ง USER ให้แอปไม่รันด้วย root
#   อย่าลืมโฟลเดอร์ที่ user นี้เขียนไฟล์ SQLite ได้ (เช่น /app/data) และตั้ง DATABASE_PATH ให้ชี้ไปที่นั่น
# TODO 9: เพิ่ม HEALTHCHECK ที่เรียก http://127.0.0.1:8000/healthz (image นี้ไม่มี curl ใช้ python แทน)
# TODO 10: สร้างไฟล์ .dockerignore ไม่ให้ส่ง .venv, .env, *.db, __pycache__, tests/ เข้า build context

FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
