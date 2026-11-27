"""Pruebas de integración de la API REST, UI HTML y endpoints de salud."""

from fastapi.testclient import TestClient

from app.config.container import build_in_memory_container
from app.main import create_app


def _build_client() -> TestClient:
    container = build_in_memory_container()
    app = create_app(container=container)
    return TestClient(app)


def test_health_endpoints() -> None:
    with _build_client() as client:
        live = client.get("/health/live")
        assert live.status_code == 200
        assert live.json()["status"] == "alive"

        ready = client.get("/health/ready")
        assert ready.status_code == 200
        assert ready.json()["database"] == "up"


def test_api_crud_flow_and_ui_rendering() -> None:
    with _build_client() as client:
        create_resp = client.post(
            "/api/v1/products",
            json={
                "name": "Laptop 14",
                "description": "16GB RAM",
                "price": "899.99",
                "stock": 4,
            },
        )
        assert create_resp.status_code == 201
        product_id = create_resp.json()["id"]

        list_resp = client.get("/api/v1/products")
        assert list_resp.status_code == 200
        assert len(list_resp.json()) == 1

        ui_resp = client.get("/")
        assert ui_resp.status_code == 200
        assert "Laptop 14" in ui_resp.text

        update_resp = client.put(
            f"/api/v1/products/{product_id}",
            json={
                "name": "Laptop 14 Pro",
                "description": "32GB RAM",
                "price": "1099.99",
                "stock": 6,
            },
        )
        assert update_resp.status_code == 200
        assert update_resp.json()["stock"] == 6

        delete_resp = client.delete(f"/api/v1/products/{product_id}")
        assert delete_resp.status_code == 204

        missing_resp = client.get(f"/api/v1/products/{product_id}")
        assert missing_resp.status_code == 404
