from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.core.config import get_settings
from app.db.session import Base, SessionLocal, engine
from app.seed import seed_data
from app.ui.routes import router as ui_router

settings = get_settings()


def create_app(*, init_db: bool = True) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI):
        if init_db:
            Base.metadata.create_all(bind=engine)
            db = SessionLocal()
            try:
                seed_data(db)
            finally:
                db.close()
        yield

    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="A role-aware finance tracking backend built for technical evaluation.",
        lifespan=lifespan,
    )
    application.mount("/static", StaticFiles(directory="app/static"), name="static")
    application.include_router(ui_router)
    application.include_router(router, prefix=settings.api_prefix)

    return application


app = create_app()
