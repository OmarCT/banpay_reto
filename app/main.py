from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.users import router as users_router
from app.core.config import Settings, get_settings
from app.core.database import Base, get_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=get_engine())
    yield


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="Production-ready REST API for managing users and consuming Studio Ghibli resources based on role.",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    app.include_router(users_router, prefix=settings.api_v1_prefix)
    @app.get("/health", tags=["health"])
    async def health():
        return {"status": "ok"}
    return app


app = create_app()
