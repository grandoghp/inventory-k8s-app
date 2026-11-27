"""Punto de entrada principal de FastAPI."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config.container import AppContainer, build_postgres_container
from app.config.logging import configure_logging
from app.presentation.error_handlers import register_error_handlers
from app.presentation.routes.api_products import router as api_products_router
from app.presentation.routes.health import router as health_router
from app.presentation.routes.stress import router as stress_router
from app.presentation.routes.web_products import router as web_products_router, templates


def create_app(container: AppContainer | None = None) -> FastAPI:
    """Construye la aplicación FastAPI inyectando el contenedor de dependencias."""
    active_container = container or build_postgres_container()
    configure_logging(active_container.settings.log_level)

    @asynccontextmanager
    async def lifespan(fastapi_app: FastAPI):
        active_container.open()
        try:
            yield
        finally:
            active_container.close()

    fastapi_app = FastAPI(
        title=active_container.settings.app_title,
        version="1.0.0",
        lifespan=lifespan,
    )
    fastapi_app.state.container = active_container

    register_error_handlers(fastapi_app, templates)
    fastapi_app.include_router(health_router)
    fastapi_app.include_router(api_products_router)
    fastapi_app.include_router(stress_router)
    fastapi_app.include_router(web_products_router)

    return fastapi_app


app = create_app()
