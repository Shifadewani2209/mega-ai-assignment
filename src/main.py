from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.api.routes import router
from src.core.errors import AppError
from src.core.logging import configure_logging, get_logger
from src.db.session import init_database

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    await init_database()
    logger.info("app_started", extra={"event_type": "lifecycle"})
    yield
    logger.info("app_stopped", extra={"event_type": "lifecycle"})


app = FastAPI(
    title="Multi-Agent LLM Orchestration Platform",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(router)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code, "message": exc.message, "details": exc.details}},
    )


@app.exception_handler(Exception)
async def unhandled_error_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("unhandled_exception", extra={"event_type": "error"})
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "internal_error", "message": "Unexpected server error", "details": {"type": type(exc).__name__}}},
    )

