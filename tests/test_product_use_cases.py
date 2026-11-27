"""Pruebas unitarias de los casos de uso usando InMemoryProductRepository."""

from decimal import Decimal
import pytest

from app.application.dtos.product_dto import CreateProductDTO, UpdateProductDTO
from app.application.use_cases.product_use_cases import ProductUseCases
from app.domain.exceptions import ProductNotFoundError, ValidationError
from app.infrastructure.persistence.in_memory_product_repository import InMemoryProductRepository


def _build_use_cases() -> ProductUseCases:
    repo = InMemoryProductRepository()
    return ProductUseCases(reader=repo, writer=repo)


def test_create_and_list_products() -> None:
    uc = _build_use_cases()
    created = uc.create_product(
        CreateProductDTO(
            name="Teclado Mecánico",
            description="Switch rojo",
            price=Decimal("79.90"),
            stock=12,
        )
    )
    assert created.id == 1
    assert created.name == "Teclado Mecánico"
    items = uc.list_products()
    assert len(items) == 1
    assert items[0].price == Decimal("79.90")


def test_update_and_delete_product() -> None:
    uc = _build_use_cases()
    created = uc.create_product(
        CreateProductDTO(name="Mouse", description="Óptico", price=Decimal("25.00"), stock=5)
    )
    assert created.id is not None

    updated = uc.update_product(
        created.id,
        UpdateProductDTO(name="Mouse Pro", description="Inalámbrico", price=Decimal("45.00"), stock=8),
    )
    assert updated.name == "Mouse Pro"
    assert updated.stock == 8

    uc.delete_product(created.id)
    with pytest.raises(ProductNotFoundError):
        uc.get_product(created.id)


def test_validation_rejects_negative_price_and_empty_name() -> None:
    uc = _build_use_cases()
    with pytest.raises(ValidationError):
        uc.create_product(
            CreateProductDTO(name="   ", description="", price=Decimal("10.00"), stock=1)
        )
    with pytest.raises(ValidationError):
        uc.create_product(
            CreateProductDTO(name="Monitor", description="", price=Decimal("-5.00"), stock=1)
        )
    with pytest.raises(ValidationError):
        uc.create_product(
            CreateProductDTO(name="Monitor", description="", price=Decimal("100.00"), stock=-1)
        )
