"""Entidad Product.

Principio SOLID — S (Single Responsibility Principle):
Esta clase tiene una única responsabilidad: modelar un producto del inventario
y garantizar sus invariantes de negocio sin conocer nada de HTTP ni SQL.
"""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.domain.exceptions import ValidationError


@dataclass
class Product:
    """Representa un producto dentro del inventario."""

    id: int | None
    name: str
    description: str
    price: Decimal
    stock: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def validate(self) -> None:
        """Valida las invariantes del producto antes de persistirlo."""
        cleaned_name = self.name.strip()
        if not cleaned_name:
            raise ValidationError("El nombre del producto es obligatorio.")
        if len(cleaned_name) > 120:
            raise ValidationError("El nombre no puede superar los 120 caracteres.")
        self.name = cleaned_name

        cleaned_description = self.description.strip()
        if len(cleaned_description) > 500:
            raise ValidationError("La descripción no puede superar los 500 caracteres.")
        self.description = cleaned_description

        if self.price < Decimal("0"):
            raise ValidationError("El precio no puede ser negativo.")

        if self.stock < 0:
            raise ValidationError("El stock no puede ser negativo.")
