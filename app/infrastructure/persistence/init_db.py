"""Script de inicialización de esquema para el initContainer en Kubernetes.

Espera a que PostgreSQL acepte conexiones, ejecuta CREATE TABLE IF NOT EXISTS
de forma idempotente y finaliza con código 0.
"""

import logging
import sys
import time

from app.config.logging import configure_logging
from app.config.settings import Settings
from app.infrastructure.persistence.database import PostgresDatabase

logger = logging.getLogger(__name__)


def main() -> int:
    """Ejecuta reintentos de conexión e inicializa el esquema."""
    settings = Settings.from_env()
    configure_logging(settings.log_level)

    max_attempts = 30
    delay_seconds = 2

    for attempt in range(1, max_attempts + 1):
        db = PostgresDatabase(dsn=settings.database_dsn, min_size=1, max_size=2)
        try:
            db.open()
            db.init_schema()
            logger.info("Base de datos lista e inicializada en el intento %d.", attempt)
            return 0
        except Exception as exc:
            logger.warning(
                "Intento %d/%d: PostgreSQL aún no responde (%s). Reintentando en %ds...",
                attempt,
                max_attempts,
                exc,
                delay_seconds,
            )
            time.sleep(delay_seconds)
        finally:
            db.close()

    logger.error("No fue posible inicializar PostgreSQL tras %d intentos.", max_attempts)
    return 1


if __name__ == "__main__":
    sys.exit(main())
