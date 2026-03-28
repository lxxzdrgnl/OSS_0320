# backend/main.py
import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from .database import Base, engine
from .config import get_settings
from .routers import portfolio, stocks, exchange, transactions

settings = get_settings()
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("portfolio")


def _run_migrations():
    """Apply any schema changes not handled by create_all."""
    with engine.connect() as conn:
        # Add exchange_rate column to transactions if it doesn't exist yet
        cols = [row[1] for row in conn.execute(
            __import__("sqlalchemy").text("PRAGMA table_info(transactions)")
        )]
        if "exchange_rate" not in cols:
            conn.execute(__import__("sqlalchemy").text(
                "ALTER TABLE transactions ADD COLUMN exchange_rate REAL"
            ))
            conn.commit()
            logger.info("Migrated transactions: added exchange_rate column")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _run_migrations()
    logger.info("DB tables initialized")
    yield


app = FastAPI(
    title="Portfolio Dashboard API",
    description="미국 주식 + 환율 연계 포트폴리오 관리 API",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(portfolio.router)
app.include_router(stocks.router)
app.include_router(exchange.router)
app.include_router(transactions.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    elapsed = round((time.time() - start) * 1000)
    logger.info(f"[{request.method}] {request.url.path} → {response.status_code} ({elapsed}ms)")
    return response


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": "VALIDATION_ERROR", "message": str(exc.errors()), "status_code": 422},
    )


@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "INTERNAL_SERVER_ERROR", "message": "서버 내부 오류가 발생했습니다.", "status_code": 500},
    )


@app.get("/health", tags=["System"], summary="헬스체크")
async def health():
    return {"status": "ok"}
