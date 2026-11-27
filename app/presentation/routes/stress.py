"""Endpoint opcional para generar presión controlada de memoria (demo de HPA).

Solo responde cuando la variable de entorno ENABLE_STRESS=true está activa.
Incluye límites de seguridad para no provocar OOMKill en pods con limit 256Mi.
"""

import logging
from threading import Lock, Timer

from fastapi import APIRouter, HTTPException, Query, Request, status

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/debug/stress", tags=["debug-stress"])

MAX_SINGLE_ALLOC_MB = 60
MAX_TOTAL_ALLOC_MB = 140

_memory_lock = Lock()
_memory_blocks: list[bytearray] = []


def _ensure_stress_enabled(request: Request) -> None:
    if not request.app.state.container.settings.enable_stress:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El endpoint de estrés está deshabilitado (ENABLE_STRESS!=true).",
        )


def _release_block(block: bytearray) -> None:
    """Libera automáticamente un bloque reservado tras vencer su TTL."""
    with _memory_lock:
        if block in _memory_blocks:
            _memory_blocks.remove(block)


@router.post("/memory")
def allocate_memory(
    request: Request,
    mb: int = Query(default=35, ge=5, le=MAX_SINGLE_ALLOC_MB),
    seconds: int = Query(default=60, ge=5, le=180),
) -> dict[str, object]:
    """Reserva un bloque de memoria temporalmente para demostrar HPA por memoria."""
    _ensure_stress_enabled(request)
    pod = request.app.state.container.settings.hostname

    with _memory_lock:
        current_mb = sum(len(item) for item in _memory_blocks) // (1024 * 1024)
        if current_mb + mb > MAX_TOTAL_ALLOC_MB:
            return {
                "pod": pod,
                "allocated_mb": 0,
                "total_allocated_mb": current_mb,
                "note": "Tope seguro por pod alcanzado; no se reservó memoria extra.",
            }

        # Llenar con bytes no nulos para asegurar asignación física (RSS) en Linux
        block = bytearray(b"A" * (mb * 1024 * 1024))
        _memory_blocks.append(block)
        total_mb = current_mb + mb

    timer = Timer(seconds, _release_block, args=(block,))
    timer.daemon = True
    timer.start()

    logger.info(
        "Estrés de memoria aplicado en pod %s: +%d MiB (total=%d MiB, ttl=%ds)",
        pod,
        mb,
        total_mb,
        seconds,
    )
    return {
        "pod": pod,
        "allocated_mb": mb,
        "total_allocated_mb": total_mb,
        "ttl_seconds": seconds,
    }


@router.get("/memory")
def memory_stress_status(request: Request) -> dict[str, object]:
    """Consulta cuánta memoria sintética mantiene reservada actualmente este pod."""
    _ensure_stress_enabled(request)
    with _memory_lock:
        total_mb = sum(len(item) for item in _memory_blocks) // (1024 * 1024)
        blocks = len(_memory_blocks)
    return {
        "pod": request.app.state.container.settings.hostname,
        "blocks": blocks,
        "total_allocated_mb": total_mb,
    }


@router.delete("/memory")
def clear_memory_stress(request: Request) -> dict[str, object]:
    """Libera de inmediato todos los bloques reservados en este pod."""
    _ensure_stress_enabled(request)
    with _memory_lock:
        _memory_blocks.clear()
    return {
        "pod": request.app.state.container.settings.hostname,
        "total_allocated_mb": 0,
    }
