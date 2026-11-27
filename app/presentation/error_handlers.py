"""Manejador centralizado de errores para rutas API y Web."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates

from app.domain.exceptions import (
    DatabaseUnavailableError,
    ProductNotFoundError,
    ValidationError,
)

logger = logging.getLogger(__name__)


def _wants_json(request: Request) -> bool:
    """Determina si la petición corresponde a la API REST o espera JSON."""
    return request.url.path.startswith("/api/") or "application/json" in request.headers.get(
        "accept", ""
    )


def register_error_handlers(app: FastAPI, templates: Jinja2Templates) -> None:
    """Registra manejadores globales para excepciones de dominio e inesperadas."""

    @app.exception_handler(ProductNotFoundError)
    async def handle_not_found(request: Request, exc: ProductNotFoundError):
        if _wants_json(request):
            return JSONResponse(status_code=404, content={"detail": str(exc)})
        return templates.TemplateResponse(
            request=request,
            name="products/list.html",
            context={
                "products": [],
                "error_message": str(exc),
                "flash_message": None,
                "pod_name": request.app.state.container.settings.hostname,
            },
            status_code=404,
        )

    @app.exception_handler(ValidationError)
    async def handle_validation(request: Request, exc: ValidationError):
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(DatabaseUnavailableError)
    async def handle_db_unavailable(request: Request, exc: DatabaseUnavailableError):
        logger.error("Base de datos no disponible: %s", exc)
        return JSONResponse(status_code=503, content={"detail": str(exc)})

    @app.exception_handler(Exception)
    async def handle_unexpected(request: Request, exc: Exception):
        logger.exception("Error inesperado procesando %s", request.url.path, exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Error interno del servidor."},
        )
