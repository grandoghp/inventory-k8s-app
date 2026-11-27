"""Puertos de repositorio para productos.

Principios SOLID aplicados:
- I (Interface Segregation Principle): Se separan las operaciones de lectura
  (`ProductReader`) de las de escritura (`ProductWriter`) y verificación de salud
  (`DatabaseHealthChecker`), evitando interfaces gigantes.
- O (Open/Closed Principle): Agregar un nuevo motor de persistencia (SQLite,
  Redis, etc.) solo requiere implementar estos protocolos sin modificar los
  casos de uso existentes.
"""

from typing import Protocol

from app.domain.entities.product import Product


class ProductReader(Protocol):
    """Puerto segregado exclusivo para consultas de productos."""

    def list_all(self) -> list[Product]:
        """Devuelve todos los productos ordenados por ID ascendente."""
        ...

    def get_by_id(self, product_id: int) -> Product | None:
        """Obtiene un producto por su ID o None si no existe."""
        ...


class ProductWriter(Protocol):
    """Puerto segregado exclusivo para mutaciones de productos."""

    def create(self, product: Product) -> Product:
        """Persiste un nuevo producto y devuelve la instancia con su ID asignado."""
        ...

    def update(self, product: Product) -> Product:
        """Actualiza un producto existente y devuelve la instancia actualizada."""
        ...

    def delete(self, product_id: int) -> bool:
        """Elimina un producto por ID. Devuelve True si existía y fue eliminado."""
        ...


class DatabaseHealthChecker(Protocol):
    """Puerto mínimo para verificar disponibilidad de la base de datos."""

    def is_healthy(self) -> bool:
        """Devuelve True si la conexión a la base de datos responde."""
        ...
