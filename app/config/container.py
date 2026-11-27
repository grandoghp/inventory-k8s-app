"""Composition Root de la aplicación.

Principio SOLID — D (Dependency Inversion Principle):
Este es el único punto del sistema donde se acoplan las implementaciones concretas
(PostgreSQL o InMemory para tests) con los puertos que esperan los casos de uso.
"""

from app.application.use_cases.product_use_cases import ProductUseCases
from app.config.settings import Settings
from app.domain.ports.product_repository import DatabaseHealthChecker
from app.infrastructure.persistence.database import PostgresDatabase, PostgresHealthChecker
from app.infrastructure.persistence.in_memory_product_repository import (
    InMemoryHealthChecker,
    InMemoryProductRepository,
)
from app.infrastructure.persistence.postgres_product_repository import PostgresProductRepository


class AppContainer:
    """Contenedor explícito de dependencias de la aplicación."""

    def __init__(
        self,
        settings: Settings,
        product_use_cases: ProductUseCases,
        health_checker: DatabaseHealthChecker,
        database: PostgresDatabase | None = None,
    ) -> None:
        self.settings = settings
        self.product_use_cases = product_use_cases
        self.health_checker = health_checker
        self.database = database

    def open(self) -> None:
        """Inicializa recursos externos (pool de conexiones y esquema)."""
        if self.database is not None:
            self.database.open()
            self.database.init_schema()

    def close(self) -> None:
        """Libera ordenadamente los recursos externos al apagar el pod."""
        if self.database is not None:
            self.database.close()


def build_postgres_container(settings: Settings | None = None) -> AppContainer:
    """Construye el contenedor de producción conectado a PostgreSQL 16."""
    cfg = settings or Settings.from_env()
    database = PostgresDatabase(
        dsn=cfg.database_dsn,
        min_size=cfg.db_pool_min,
        max_size=cfg.db_pool_max,
    )
    repository = PostgresProductRepository(database=database)
    use_cases = ProductUseCases(reader=repository, writer=repository)
    health_checker = PostgresHealthChecker(database=database)
    return AppContainer(
        settings=cfg,
        product_use_cases=use_cases,
        health_checker=health_checker,
        database=database,
    )


def build_in_memory_container(settings: Settings | None = None) -> AppContainer:
    """Construye un contenedor aislado en memoria para tests unitarios y de API."""
    cfg = settings or Settings.from_env()
    repository = InMemoryProductRepository()
    use_cases = ProductUseCases(reader=repository, writer=repository)
    health_checker = InMemoryHealthChecker()
    return AppContainer(
        settings=cfg,
        product_use_cases=use_cases,
        health_checker=health_checker,
        database=None,
    )
