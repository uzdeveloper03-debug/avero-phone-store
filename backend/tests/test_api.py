from fastapi.testclient import TestClient
from app.main import app
def test_health():
 r=TestClient(app).get("/health");assert r.status_code==200 and r.json()["status"]=="ok"
def test_product_create_and_list():
 c=TestClient(app);p={"brand":"Apple","model":"Test iPhone","condition":"new","variants":[{"color":"Black","storage_gb":128,"ram_gb":8,"price_uzs":"5000000"}]};r=c.post("/api/admin/products",json=p);assert r.status_code==201,r.text;assert r.json()["variants"][0]["storage_gb"]==128;assert any(x["model"]=="Test iPhone" for x in c.get("/api/products").json())
def test_missing_variant_404():
 r=TestClient(app).post("/api/installment-applications",json={"variant_id":999999,"name":"Test User","phone":"+998901234567","address":"Test street Tashkent"});assert r.status_code==404
