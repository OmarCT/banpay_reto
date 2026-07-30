from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import Settings, get_settings

Base = declarative_base()
_engine = None
_SessionLocal = None


def get_engine(settings: Settings | None = None):
    global _engine
    if _engine is None:
        current_settings = settings or get_settings()
        _engine = create_engine(
            current_settings.database_url,
            connect_args={"check_same_thread": False} if current_settings.database_url.startswith("sqlite") else {},
            future=True,
        )
    return _engine


def get_session_local(settings: Settings | None = None):
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=get_engine(settings))
    return _SessionLocal


def get_db():
    db = get_session_local()()
    try:
        yield db
    finally:
        db.close()
