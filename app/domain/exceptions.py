"""Excepciones de dominio independientes de la infraestructura y HTTP."""


class DomainError(Exception):
    """Excepción base de la capa de dominio."""


class ValidationError(DomainError):
    """Error lanzado cuando una regla o invariante de negocio no se cumple."""


class ProductNotFoundError(DomainError):
    """Error lanzado cuando el producto solicitado no existe."""

    def __init__(self, product_id: int) -> None:
        self.product_id = product_id
        super().__init__(f"Producto con id={product_id} no encontrado.")


class DatabaseUnavailableError(DomainError):
    """Error lanzado cuando la capa de persistencia no está disponible."""
