"""
FastAPI application entry point for Evolution of Todo — Phase II.
"""

from contextlib import asynccontextmanager
import json
import logging
import sys
import time
import uuid

from fastapi import Depends, FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlmodel import Session, text

from app.api.routes import auth, tasks
from app.core.config import get_settings
from app.core.database import create_db_and_tables, get_session
from app.core.rate_limit import SlidingWindowRateLimiter

logger = logging.getLogger("phase2.api")
if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    logger.addHandler(handler)
logger.setLevel(logging.INFO)

AUTH_RATE_LIMITED_PATHS = {"/api/auth/login", "/api/auth/register"}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Validate production security settings and initialize database schema."""
    settings = get_settings()
    settings.validate_production_safety()
    create_db_and_tables()
    yield


settings = get_settings()
auth_limiter = SlidingWindowRateLimiter(max_requests=settings.auth_rate_limit_per_minute)

app = FastAPI(
    title=settings.app_name,
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.environment != "production" else None,
    redoc_url="/redoc" if settings.environment != "production" else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


@app.middleware("http")
async def security_and_tracing_middleware(request: Request, call_next):
    """Enforce auth rate limiting, correlation ID tracing, and security headers."""
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    started = time.perf_counter()

    if request.method == "POST" and request.url.path in AUTH_RATE_LIMITED_PATHS:
        allowed, retry_after = auth_limiter.allow(_client_ip(request))
        if not allowed:
            response = JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Too many authentication attempts. Please try again shortly."},
                headers={"Retry-After": str(retry_after), "X-Request-ID": request_id},
            )
            return response

    response = await call_next(request)
    duration_ms = round((time.perf_counter() - started) * 1000, 2)

    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"

    logger.info(
        json.dumps(
            {
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": duration_ms,
            }
        )
    )
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Prevent internal stack traces from leaking in HTTP responses."""
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    logger.error(
        json.dumps(
            {
                "request_id": request_id,
                "event": "unhandled_exception",
                "path": request.url.path,
                "error_type": type(exc).__name__,
            }
        )
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error", "request_id": request_id},
        headers={"X-Request-ID": request_id},
    )


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Lightweight liveness probe endpoint."""
    return {
        "status": "ok",
        "phase": "phase-2",
        "environment": settings.environment,
        "storage": settings.storage_backend,
    }


@app.get("/ready", tags=["health"])
def readiness_check(session: Session = Depends(get_session)):
    """Database readiness probe verifying active DB connectivity."""
    try:
        session.exec(text("SELECT 1"))
    except Exception:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "unavailable", "database": "unreachable"},
        )
    return {"status": "ready", "database": settings.storage_backend}


app.include_router(auth.router)
app.include_router(tasks.router)
