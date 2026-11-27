"""Rutas Web (UI server-side con Jinja2) para gestión CRUD de inventario."""

from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import quote_plus

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.application.dtos.product_dto import CreateProductDTO, UpdateProductDTO
from app.application.use_cases.product_use_cases import ProductUseCases
from app.domain.exceptions import ValidationError

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

router = APIRouter(tags=["products-ui"])


def _use_cases(request: Request) -> ProductUseCases:
    return request.app.state.container.product_use_cases


def _pod_name(request: Request) -> str:
    return request.app.state.container.settings.hostname


def _parse_numeric_fields(raw_price: str, raw_stock: str) -> tuple[Decimal, int]:
    """Valida y convierte precio y stock desde formularios HTML."""
    try:
        price = Decimal(raw_price.strip())
    except (InvalidOperation, AttributeError) as exc:
        raise ValidationError("El precio debe ser un número válido (ej. 49.99).") from exc

    try:
        stock = int(raw_stock.strip())
    except (ValueError, AttributeError) as exc:
        raise ValidationError("El stock debe ser un número entero válido.") from exc

    return price, stock


@router.get("/", response_class=HTMLResponse)
def list_products_page(request: Request, msg: str | None = None):
    """Página principal con la tabla del inventario."""
    products = _use_cases(request).list_products()
    return templates.TemplateResponse(
        request=request,
        name="products/list.html",
        context={
            "products": products,
            "flash_message": msg,
            "error_message": None,
            "pod_name": _pod_name(request),
        },
    )


@router.get("/products/new", response_class=HTMLResponse)
def new_product_form(request: Request):
    """Muestra el formulario para crear un producto."""
    return templates.TemplateResponse(
        request=request,
        name="products/form.html",
        context={
            "mode": "create",
            "product": {"name": "", "description": "", "price": "0.00", "stock": "0"},
            "action_url": "/products/new",
            "error_message": None,
            "pod_name": _pod_name(request),
        },
    )


@router.post("/products/new")
def create_product_submit(
    request: Request,
    name: str = Form(default=""),
    description: str = Form(default=""),
    price: str = Form(default=""),
    stock: str = Form(default=""),
):
    """Procesa el formulario de creación de producto."""
    try:
        parsed_price, parsed_stock = _parse_numeric_fields(price, stock)
        _use_cases(request).create_product(
            CreateProductDTO(
                name=name,
                description=description,
                price=parsed_price,
                stock=parsed_stock,
            )
        )
        return RedirectResponse(
            url=f"/?msg={quote_plus('Producto creado correctamente.')}",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    except ValidationError as exc:
        return templates.TemplateResponse(
            request=request,
            name="products/form.html",
            context={
                "mode": "create",
                "product": {
                    "name": name,
                    "description": description,
                    "price": price,
                    "stock": stock,
                },
                "action_url": "/products/new",
                "error_message": str(exc),
                "pod_name": _pod_name(request),
            },
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )


@router.get("/products/{product_id}", response_class=HTMLResponse)
def product_detail_page(product_id: int, request: Request):
    """Muestra el detalle de un producto específico."""
    product = _use_cases(request).get_product(product_id)
    return templates.TemplateResponse(
        request=request,
        name="products/detail.html",
        context={
            "product": product,
            "pod_name": _pod_name(request),
        },
    )


@router.get("/products/{product_id}/edit", response_class=HTMLResponse)
def edit_product_form(product_id: int, request: Request):
    """Muestra el formulario precargado para editar un producto."""
    product = _use_cases(request).get_product(product_id)
    return templates.TemplateResponse(
        request=request,
        name="products/form.html",
        context={
            "mode": "edit",
            "product": {
                "id": product.id,
                "name": product.name,
                "description": product.description,
                "price": str(product.price),
                "stock": str(product.stock),
            },
            "action_url": f"/products/{product.id}/edit",
            "error_message": None,
            "pod_name": _pod_name(request),
        },
    )


@router.post("/products/{product_id}/edit")
def update_product_submit(
    product_id: int,
    request: Request,
    name: str = Form(default=""),
    description: str = Form(default=""),
    price: str = Form(default=""),
    stock: str = Form(default=""),
):
    """Procesa el formulario de edición de producto."""
    try:
        parsed_price, parsed_stock = _parse_numeric_fields(price, stock)
        _use_cases(request).update_product(
            product_id,
            UpdateProductDTO(
                name=name,
                description=description,
                price=parsed_price,
                stock=parsed_stock,
            ),
        )
        return RedirectResponse(
            url=f"/?msg={quote_plus('Producto actualizado correctamente.')}",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    except ValidationError as exc:
        return templates.TemplateResponse(
            request=request,
            name="products/form.html",
            context={
                "mode": "edit",
                "product": {
                    "id": product_id,
                    "name": name,
                    "description": description,
                    "price": price,
                    "stock": stock,
                },
                "action_url": f"/products/{product_id}/edit",
                "error_message": str(exc),
                "pod_name": _pod_name(request),
            },
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )


@router.post("/products/{product_id}/delete")
def delete_product_submit(product_id: int, request: Request):
    """Elimina un producto desde la UI y redirige al listado."""
    _use_cases(request).delete_product(product_id)
    return RedirectResponse(
        url=f"/?msg={quote_plus('Producto eliminado correctamente.')}",
        status_code=status.HTTP_303_SEE_OTHER,
    )
