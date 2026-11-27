"""Rutas REST API bajo /api/v1/products."""

from fastapi import APIRouter, Request, Response, status

from app.application.dtos.product_dto import CreateProductDTO, UpdateProductDTO
from app.application.use_cases.product_use_cases import ProductUseCases
from app.presentation.schemas.product_schema import (
    ProductCreateSchema,
    ProductResponseSchema,
    ProductUpdateSchema,
)

router = APIRouter(prefix="/api/v1/products", tags=["products-api"])


def _get_use_cases(request: Request) -> ProductUseCases:
    return request.app.state.container.product_use_cases


@router.get("", response_model=list[ProductResponseSchema])
def list_products_api(request: Request) -> list[ProductResponseSchema]:
    """Lista todos los productos en formato JSON."""
    products = _get_use_cases(request).list_products()
    return [ProductResponseSchema.from_entity(item) for item in products]


@router.post(
    "",
    response_model=ProductResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_product_api(
    payload: ProductCreateSchema, request: Request
) -> ProductResponseSchema:
    """Crea un producto nuevo vía API REST."""
    dto = CreateProductDTO(
        name=payload.name,
        description=payload.description,
        price=payload.price,
        stock=payload.stock,
    )
    created = _get_use_cases(request).create_product(dto)
    return ProductResponseSchema.from_entity(created)


@router.get("/{product_id}", response_model=ProductResponseSchema)
def get_product_api(product_id: int, request: Request) -> ProductResponseSchema:
    """Obtiene un producto por su ID."""
    product = _get_use_cases(request).get_product(product_id)
    return ProductResponseSchema.from_entity(product)


@router.put("/{product_id}", response_model=ProductResponseSchema)
def update_product_api(
    product_id: int, payload: ProductUpdateSchema, request: Request
) -> ProductResponseSchema:
    """Actualiza un producto existente por su ID."""
    dto = UpdateProductDTO(
        name=payload.name,
        description=payload.description,
        price=payload.price,
        stock=payload.stock,
    )
    updated = _get_use_cases(request).update_product(product_id, dto)
    return ProductResponseSchema.from_entity(updated)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product_api(product_id: int, request: Request) -> Response:
    """Elimina un producto existente por su ID."""
    _get_use_cases(request).delete_product(product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
