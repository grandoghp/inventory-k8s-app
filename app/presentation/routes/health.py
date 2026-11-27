"""Endpoints de salud para livenessProbe y readinessProbe en Kubernetes."""

from fastapi import APIRouter, Request, Response, status

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
def liveness_check(request: Request) -> dict[str, str]:
    """Indica que el proceso Python/FastAPI está vivo."""
    return {
        "status": "alive",
        "pod": request.app.state.container.settings.hostname,
    }


@router.get("/ready")
def readiness_check(request: Request, response: Response) -> dict[str, str]:
    """Verifica que el pod puede atender tráfico y conectarse a PostgreSQL."""
    container = request.app.state.container
    if container.health_checker.is_healthy():
        return {
            "status": "ready",
            "database": "up",
            "pod": container.settings.hostname,
        }

    response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {
        "status": "not_ready",
        "database": "down",
        "pod": container.settings.hostname,
    }
