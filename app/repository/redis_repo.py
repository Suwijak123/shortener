"""repository ที่เก็บข้อมูลใน Redis (บทที่ 4: ให้มาพร้อม starter ไม่ต้องเขียนเอง)

ลิงก์หนึ่งอันเก็บเป็น hash หนึ่งก้อน key = "link:<รหัส>" มี field url, clicks, created_at
ดูในเครื่องได้ด้วย:  redis-cli HGETALL link:abc123
เทียบกับ sqlite.py: ทำงานแบบเดียวกันทุกเมธอด แค่เปลี่ยนจากคำสั่ง SQL เป็นคำสั่งของ Redis
"""

import redis

from app.repository.base import Link, LinkRepository

KEY_PREFIX = "link:"


class RedisLinkRepository(LinkRepository):
    def __init__(self, client: redis.Redis):
        # รับ client จากข้างนอก: แอปจริงส่ง redis.Redis ส่วน test ส่ง fakeredis.FakeRedis
        # client ต้องสร้างด้วย decode_responses=True เพื่อให้อ่านค่าออกมาเป็น str
        self.r = client

    def _key(self, code: str) -> str:
        return KEY_PREFIX + code

    def add(self, link: Link) -> None:
        # HSETNX เขียน field เฉพาะเมื่อยังไม่มี จึงกันรหัสซ้ำได้ (คล้าย PRIMARY KEY ของ SQLite)
        if not self.r.hsetnx(self._key(link.code), "url", link.url):
            raise ValueError(f"รหัส {link.code} มีอยู่แล้ว")
        self.r.hset(
            self._key(link.code),
            mapping={"clicks": link.clicks, "created_at": link.created_at},
        )

    def get(self, code: str) -> Link | None:
        data = self.r.hgetall(self._key(code))
        if not data:
            return None
        return Link(code, data["url"], int(data["clicks"]), data["created_at"])

    def increment_clicks(self, code: str) -> None:
        # HINCRBY บวกเลขในฝั่ง Redis ทีเดียว ไม่ต้องอ่านมาบวกเอง จึงไม่นับหายเมื่อคลิกพร้อมกัน
        # เช็คก่อนว่ามีลิงก์นี้ ไม่อย่างนั้น Redis จะสร้าง hash ครึ่งๆ กลางๆ ที่ไม่มี url
        if self.r.exists(self._key(code)):
            self.r.hincrby(self._key(code), "clicks", 1)

    def ping(self) -> None:
        self.r.ping()  # ต่อ Redis ไม่ได้จะโยน redis.ConnectionError
