"""Repositorio en memoria para tests unitarios e integración ligera.

Principio SOLID — L (Liskov Substitution Principle):
Implementa `ProductReader` y `ProductWriter` manteniendo el mismo contrato que
`PostgresProductRepository` (IDs autoincrementales, marcas de tiempo UTC y copias
defensivas), de modo que los casos de uso funcionan igual sin base de datos real.
"""

from copy import deepcopy
from datetime import datetime, timezone
from threading import Lock

from app.domain.entities.product import Product


class InMemoryProductRepository:
    """Adaptador de persistencia en memoria para pruebas."""

    def __init__(self) -> None:
        self._items: dict[int, Product] = {}
        self._next_id = 1
        self._lock = Lock()

    def list_all(self) -> list[Product]:
        """Devuelve todos los productos ordenados por ID ascendente."""
        with self._lock:
            return [deepcopy(self._items[key]) for key in sorted(self._items)]

    def get_by_id(self, product_id: int) -> Product | None:
        """Obtiene una copia del producto por ID o None si no existe."""
        with self._lock:
            item = self._items.get(product_id)
            return deepcopy(item) if item is not None else None

    def create(self, product: Product) -> Product:
        """Almacena un producto nuevo asignando ID y timestamps UTC."""
        now = datetime.now(timezone.utc)
        with self._lock:
            assigned_id = self._next_id
            self._next_id += 1
            stored = Product(
                id=assigned_id,
                name=product.name,
                description=product.description,
                price=product.price,
                stock=product.stock,
                created_at=now,
                updated_at=now,
            )
            self._items[assigned_id] = stored
            return deepcopy(stored)

    def update(self, product: Product) -> Product:
        """Actualiza un producto existente preservando created_at."""
        assert product.id is not None
        now = datetime.now(timezone.utc)
        with self._lock:
            existing = self._items[product.id]
            updated = Product(
                id=product.id,
                name=product.name,
                description=product.description,
                price=product.price,
                stock=product.stock,
                created_at=existing.created_at,
                updated_at=now,
            )
            self._items[product.id] = updated
            return deepcopy(updated)

    def delete(self, product_id: int) -> bool:
        """Elimina un producto por ID y devuelve True si existía."""
        with self._lock:
            return self._items.pop(product_id, None) is not None


class InMemoryHealthChecker:
    """Simulador de DatabaseHealthChecker para pruebas."""

    def __init__(self, healthy: bool = True) -> None:
        self.healthy = healthy

    def is_healthy(self) -> bool:
        """Retorna el estado configurado de salud."""
        return self.healthy
