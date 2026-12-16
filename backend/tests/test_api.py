from fastapi.testclient import TestClient

from app.main import app


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


def test_product_create_and_list():
    payload = {
        "brand": "Apple",
        "model": "Test iPhone",
        "condition": "new",
        "variants": [{"color": "Black", "storage_gb": 128, "ram_gb": 8, "price_uzs": "5000000"}],
    }
    with TestClient(app) as client:
        response = client.post("/api/admin/products", json=payload)
        assert response.status_code == 201, response.text
        assert response.json()["variants"][0]["storage_gb"] == 128
        assert any(item["model"] == "Test iPhone" for item in client.get("/api/products").json())


def test_missing_variant_404():
    payload = {
        "variant_id": 999999,
        "name": "Test User",
        "phone": "+998901234567",
        "address": "Test street Tashkent",
    }
    with TestClient(app) as client:
        response = client.post("/api/installment-applications", json=payload)
        assert response.status_code == 404
