from collections.abc import Generator
from threading import Lock

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import get_settings
settings = get_settings()
database_url = settings.database_url

if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql+psycopg://", 1)
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)

engine = create_engine(
    database_url,
    connect_args={"check_same_thread": False} if database_url.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
_db_initialized = False
_db_init_lock = Lock()


def initialize_database() -> None:
    global _db_initialized
    if _db_initialized:
        return

    with _db_init_lock:
        if _db_initialized:
            return

        from app.seed import seed_data

        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        try:
            seed_data(db)
        finally:
            db.close()
        _db_initialized = True


def get_db() -> Generator:
    initialize_database()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
