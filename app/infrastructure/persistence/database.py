"""Gestión de pool de conexiones PostgreSQL, esquema inicial y health check."""

from contextlib import contextmanager
import logging
from typing import Iterator

from psycopg import Connection
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.domain.exceptions import DatabaseUnavailableError

logger = logging.getLogger(__name__)

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    price NUMERIC(12, 2) NOT NULL CHECK (price >= 0),
    stock INTEGER NOT NULL CHECK (stock >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""


class PostgresDatabase:
    """Administra el pool de conexiones hacia PostgreSQL 16."""

    def __init__(self, dsn: str, min_size: int = 1, max_size: int = 5) -> None:
        self._dsn = dsn
        self._min_size = min_size
        self._max_size = max_size
        self._pool: ConnectionPool | None = None

    def open(self) -> None:
        """Abre el pool de conexiones si aún no está inicializado."""
        if self._pool is None:
            self._pool = ConnectionPool(
                conninfo=self._dsn,
                min_size=self._min_size,
                max_size=self._max_size,
                open=True,
                kwargs={"row_factory": dict_row},
            )
            logger.info("Pool de conexiones PostgreSQL abierto.")

    def close(self) -> None:
        """Cierra el pool de conexiones de forma segura."""
        if self._pool is not None:
            self._pool.close()
            self._pool = None
            logger.info("Pool de conexiones PostgreSQL cerrado.")

    @contextmanager
    def get_connection(self) -> Iterator[Connection]:
        """Obtiene una conexión del pool o lanza DatabaseUnavailableError."""
        if self._pool is None:
            raise DatabaseUnavailableError("El pool de conexiones no está inicializado.")
        try:
            with self._pool.connection(timeout=5.0) as conn:
                yield conn
        except Exception as exc:
            logger.error("Error de conexión con PostgreSQL", exc_info=exc)
            raise DatabaseUnavailableError("No se pudo conectar con PostgreSQL.") from exc

    def init_schema(self) -> None:
        """Crea la tabla products de forma idempotente si no existe."""
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(SCHEMA_SQL)
            conn.commit()
        logger.info("Esquema de base de datos verificado correctamente.")


class PostgresHealthChecker:
    """Implementación de DatabaseHealthChecker para PostgreSQL."""

    def __init__(self, database: PostgresDatabase) -> None:
        self._database = database

    def is_healthy(self) -> bool:
        """Ejecuta una consulta mínima para validar la conectividad con PostgreSQL."""
        try:
            with self._database.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1;")
                    cur.fetchone()
            return True
        except Exception:
            return False
