"""Objetos de transferencia de datos (DTOs) para casos de uso de productos."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class CreateProductDTO:
    """Datos requeridos para registrar un nuevo producto."""

    name: str
    description: str
    price: Decimal
    stock: int


@dataclass(frozen=True)
class UpdateProductDTO:
    """Datos requeridos para actualizar un producto existente."""

    name: str
    description: str
    price: Decimal
    stock: int
