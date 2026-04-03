from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.core.config import get_settings
from app.ui.routes import router as ui_router

settings = get_settings()


def create_app(*, init_db: bool = True) -> FastAPI:
    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="A role-aware finance tracking backend built for technical evaluation.",
    )
    application.mount("/static", StaticFiles(directory="app/static"), name="static")
    application.include_router(ui_router)
    application.include_router(router, prefix=settings.api_prefix)

    return application


app = create_app()
