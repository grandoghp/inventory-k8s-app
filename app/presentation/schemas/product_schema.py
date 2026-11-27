"""Esquemas Pydantic para el recurso Product en /api/v1/products."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.domain.entities.product import Product


class ProductCreateSchema(BaseModel):
    """Payload JSON para crear un producto."""

    name: str = Field(..., min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)
    price: Decimal = Field(..., ge=0)
    stock: int = Field(..., ge=0)


class ProductUpdateSchema(BaseModel):
    """Payload JSON para actualizar un producto existente."""

    name: str = Field(..., min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)
    price: Decimal = Field(..., ge=0)
    stock: int = Field(..., ge=0)


class ProductResponseSchema(BaseModel):
    """Representación JSON pública de un producto."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    price: Decimal
    stock: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def from_entity(cls, product: Product) -> "ProductResponseSchema":
        """Mapea una entidad de dominio Product al esquema de respuesta HTTP."""
        assert product.id is not None
        return cls(
            id=product.id,
            name=product.name,
            description=product.description,
            price=product.price,
            stock=product.stock,
            created_at=product.created_at,
            updated_at=product.updated_at,
        )
