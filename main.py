import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from app.api.v1.router import api_router
from app.core.cache_config import SettingsCache
from app.api.dependencies import AsyncSessionMaker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    async with AsyncSessionMaker() as db:
        await SettingsCache.refresh(db)

    yield

    # shutdown (optional cleanup)
    await AsyncSessionMaker().close()


app = FastAPI(lifespan=lifespan)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error on {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected server error occurred. Please try again later."},
    )

app.include_router(api_router, prefix="/api/v1")