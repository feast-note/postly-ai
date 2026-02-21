import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.core.log import logger
from app.api.health import router as health_router
from app.api.ai import router as ai_router


def _setup_langsmith() -> None:
    """LangSmith 추적 환경변수를 OS에 주입합니다."""
    os.environ["LANGSMITH_TRACING"] = settings.langsmith_tracing
    if settings.langsmith_api_key:
        os.environ["LANGSMITH_API_KEY"] = settings.langsmith_api_key
    os.environ["LANGSMITH_PROJECT"] = settings.langsmith_project
    logger.info(f"LangSmith 설정 — tracing={settings.langsmith_tracing}, project={settings.langsmith_project}")


def create_app() -> FastAPI:
    _setup_langsmith()

    app = FastAPI(
        title="Postly AI",
        description="AI-powered post categorization for Postly",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router, tags=["health"])
    app.include_router(ai_router, prefix="/ai", tags=["ai"])

    logger.info("Postly AI 서버 초기화 완료")
    return app


app = create_app()
