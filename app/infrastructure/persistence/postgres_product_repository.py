"""Repositorio de productos respaldado por PostgreSQL 16.

Principios SOLID aplicados:
- L (Liskov Substitution Principle): Intercambiable 1:1 con `InMemoryProductRepository`
  respetando exactamente las mismas precondiciones y poscondiciones.
- O (Open/Closed Principle): Implementa `ProductReader` y `ProductWriter` sin
  alterar la capa de aplicación ni de dominio.
"""

from typing import Any

from app.domain.entities.product import Product
from app.infrastructure.persistence.database import PostgresDatabase


class PostgresProductRepository:
    """Adaptador PostgreSQL que implementa ProductReader y ProductWriter."""

    def __init__(self, database: PostgresDatabase) -> None:
        self._database = database

    @staticmethod
    def _to_entity(row: dict[str, Any]) -> Product:
        """Convierte una fila de PostgreSQL en una entidad de dominio Product."""
        return Product(
            id=int(row["id"]),
            name=str(row["name"]),
            description=str(row["description"]),
            price=row["price"],
            stock=int(row["stock"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def list_all(self) -> list[Product]:
        """Consulta todos los productos ordenados por ID ascendente."""
        query = """
            SELECT id, name, description, price, stock, created_at, updated_at
            FROM products
            ORDER BY id ASC;
        """
        with self._database.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                rows = cur.fetchall()
        return [self._to_entity(row) for row in rows]

    def get_by_id(self, product_id: int) -> Product | None:
        """Busca un producto por su clave primaria."""
        query = """
            SELECT id, name, description, price, stock, created_at, updated_at
            FROM products
            WHERE id = %s;
        """
        with self._database.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (product_id,))
                row = cur.fetchone()
        return self._to_entity(row) if row else None

    def create(self, product: Product) -> Product:
        """Inserta un nuevo producto y retorna el registro generado."""
        query = """
            INSERT INTO products (name, description, price, stock)
            VALUES (%s, %s, %s, %s)
            RETURNING id, name, description, price, stock, created_at, updated_at;
        """
        with self._database.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    query,
                    (product.name, product.description, product.price, product.stock),
                )
                row = cur.fetchone()
            conn.commit()
        return self._to_entity(row)

    def update(self, product: Product) -> Product:
        """Actualiza un producto existente y retorna la entidad resultante."""
        query = """
            UPDATE products
            SET name = %s,
                description = %s,
                price = %s,
                stock = %s,
                updated_at = NOW()
            WHERE id = %s
            RETURNING id, name, description, price, stock, created_at, updated_at;
        """
        with self._database.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    query,
                    (
                        product.name,
                        product.description,
                        product.price,
                        product.stock,
                        product.id,
                    ),
                )
                row = cur.fetchone()
            conn.commit()
        return self._to_entity(row)

    def delete(self, product_id: int) -> bool:
        """Elimina un producto por ID y devuelve True si existía."""
        query = "DELETE FROM products WHERE id = %s;"
        with self._database.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (product_id,))
                deleted = cur.rowcount > 0
            conn.commit()
        return deleted
