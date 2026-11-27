"""Casos de uso CRUD de productos.

Principios SOLID aplicados:
- S (Single Responsibility Principle): Orquesta exclusivamente las reglas de
  aplicación para el ciclo de vida del producto.
- O (Open/Closed Principle): Abierto a nuevas implementaciones de persistencia
  sin modificar esta clase.
- D (Dependency Inversion Principle): Depende únicamente de las abstracciones
  `ProductReader` y `ProductWriter`, nunca de PostgreSQL ni de memoria.
"""

from app.application.dtos.product_dto import CreateProductDTO, UpdateProductDTO
from app.domain.entities.product import Product
from app.domain.exceptions import ProductNotFoundError
from app.domain.ports.product_repository import ProductReader, ProductWriter


class ProductUseCases:
    """Servicios de aplicación para gestionar el inventario de productos."""

    def __init__(self, reader: ProductReader, writer: ProductWriter) -> None:
        self._reader = reader
        self._writer = writer

    def list_products(self) -> list[Product]:
        """Lista todos los productos del inventario."""
        return self._reader.list_all()

    def get_product(self, product_id: int) -> Product:
        """Obtiene el detalle de un producto o lanza ProductNotFoundError."""
        product = self._reader.get_by_id(product_id)
        if product is None:
            raise ProductNotFoundError(product_id)
        return product

    def create_product(self, dto: CreateProductDTO) -> Product:
        """Crea y valida un nuevo producto en el inventario."""
        product = Product(
            id=None,
            name=dto.name,
            description=dto.description,
            price=dto.price,
            stock=dto.stock,
        )
        product.validate()
        return self._writer.create(product)

    def update_product(self, product_id: int, dto: UpdateProductDTO) -> Product:
        """Actualiza un producto existente verificando primero su existencia."""
        existing = self._reader.get_by_id(product_id)
        if existing is None:
            raise ProductNotFoundError(product_id)

        updated = Product(
            id=existing.id,
            name=dto.name,
            description=dto.description,
            price=dto.price,
            stock=dto.stock,
            created_at=existing.created_at,
        )
        updated.validate()
        return self._writer.update(updated)

    def delete_product(self, product_id: int) -> None:
        """Elimina un producto por ID o lanza ProductNotFoundError si no existe."""
        deleted = self._writer.delete(product_id)
        if not deleted:
            raise ProductNotFoundError(product_id)
