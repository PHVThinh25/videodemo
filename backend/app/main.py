# app/main.py
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# JSON response class (orjson nếu đã cài)
try:
    from fastapi.responses import ORJSONResponse
    DEFAULT_RESPONSE_CLASS = ORJSONResponse
except Exception:
    from fastapi.responses import JSONResponse
    DEFAULT_RESPONSE_CLASS = JSONResponse

# ==== Env cấu hình cơ bản ====
APP_NAME = os.getenv("APP_NAME", "Social Automation API")
APP_ENV = os.getenv("APP_ENV", "dev")
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]
# Nếu muốn có prefix tùy chọn (rỗng mặc định)
API_PREFIX = os.getenv("API_PREFIX", "")  # ví dụ: "", "/api", "/api/v1"

# ==== Import routers từ app/routers ====
from app.routers import (
    analytics,
    auth,
    media,
    pages,
    posts,
    roles,
    schedule,
    template,
    videos,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Khởi tạo tài nguyên (VD: scheduler/redis) nếu cần
    yield
    # Đóng tài nguyên nếu cần

tags_metadata = [
    {"name": "auth", "description": "Đăng nhập/refresh/me"},
    {"name": "pages", "description": "Kết nối & quản lý Facebook Page"},
    {"name": "posts", "description": "Đăng bài/ảnh/video, insights"},
    {"name": "videos", "description": "Upload/nhập & xử lý video"},
    {"name": "media", "description": "Thư viện media"},
    {"name": "schedule", "description": "Lịch đăng"},
    {"name": "analytics", "description": "Tổng quan & top posts"},
    {"name": "roles", "description": "Người dùng & vai trò"},
    {"name": "template", "description": "Template caption/hashtag"},
]

app = FastAPI(
    title=APP_NAME,
    version=os.getenv("APP_VERSION", "1.0.0"),
    docs_url=os.getenv("DOCS_URL", "/docs"),
    redoc_url=os.getenv("REDOC_URL", "/redoc"),
    openapi_url=os.getenv("OPENAPI_URL", "/openapi.json"),
    default_response_class=DEFAULT_RESPONSE_CLASS,
    openapi_tags=tags_metadata,
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS if CORS_ORIGINS != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers (không bắt buộc prefix). Nếu muốn, đặt API_PREFIX="/api"
app.include_router(auth.router,    prefix=API_PREFIX)
app.include_router(pages.router,   prefix=API_PREFIX)
app.include_router(posts.router,   prefix=API_PREFIX)
app.include_router(videos.router,  prefix=API_PREFIX)
app.include_router(media.router,   prefix=API_PREFIX)
app.include_router(schedule.router,prefix=API_PREFIX)
app.include_router(analytics.router,prefix=API_PREFIX)
app.include_router(roles.router,   prefix=API_PREFIX)
app.include_router(template.router,prefix=API_PREFIX)

@app.get("/healthz", tags=["_internal"])
async def healthz():
    return {"status": "ok", "env": APP_ENV}

@app.get("/", tags=["_internal"])
async def root():
    return {"name": APP_NAME, "docs": "/docs", "api_prefix": API_PREFIX}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=os.getenv("HOST","0.0.0.0"),
                port=int(os.getenv("PORT","8000")),
                reload=os.getenv("RELOAD","true").lower()=="true")
