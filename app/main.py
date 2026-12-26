"""จุดเริ่มของแอป: อ่าน config → ตั้ง log → ประกอบ repository + service + api

รันด้วย:  uvicorn app.main:app --port 8000 --no-access-log   (หรือ make run)
"""

import time

import redis
from fastapi import FastAPI, Request

from app.api import links, web
from app.config import Settings, load_settings
from app.logging_setup import setup_logging
from app.repository import LinkRepository, RedisLinkRepository, SQLiteLinkRepository
from app.service import LinkService


def create_repository(settings: Settings) -> LinkRepository:
    """เลือกที่เก็บข้อมูลตาม env var STORAGE (sqlite หรือ redis)"""
    if settings.storage == "redis":
        # from_url ยังไม่ต่อ Redis จริง จะต่อเมื่อใช้คำสั่งแรก จึงเปิดแอปได้แม้ Redis ยังไม่พร้อม
        # ตั้ง timeout ไว้ ถ้า Redis ล่ม /healthz จะตอบ 503 ภายในไม่กี่วินาที ไม่ค้าง
        # (timeout 2 วินาที บวกการลองใหม่อัตโนมัติของ redis-py)
        client = redis.Redis.from_url(
            settings.redis_url,
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2,
        )
        return RedisLinkRepository(client)
    return SQLiteLinkRepository(settings.database_path)


def create_app() -> FastAPI:
    settings = load_settings()
    log = setup_logging(settings.log_level)

    repo = create_repository(settings)
    app = FastAPI(title="ลิงก์สั้น")
    app.state.service = LinkService(repo, settings.base_url)

    # ลำดับสำคัญ: web มี /{code} ที่จับทุก path จึงต้องมาหลังสุด
    app.include_router(links.router)
    app.include_router(web.router)

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        """เขียน log หนึ่งบรรทัดต่อหนึ่ง request"""
        start = time.perf_counter()
        response = await call_next(request)
        log.info(
            "request",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": round((time.perf_counter() - start) * 1000, 1),
            },
        )
        return response

    log.info(
        "แอปพร้อมทำงาน",
        extra={"base_url": settings.base_url, "storage": settings.storage},
    )
    return app


app = create_app()
