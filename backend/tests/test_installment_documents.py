import base64

from fastapi.testclient import TestClient

from app.main import app, settings


def test_installment_passport_upload_download_and_deletion(monkeypatch):
    monkeypatch.setattr(
        settings,
        "passport_encryption_key",
        base64.urlsafe_b64encode(b"avero-test-encryption-key-32byte"[:32]).decode(),
    )
    front = b"\xff\xd8\xfffront-test-image"
    product_payload = {
        "brand": "AVERO Test",
        "model": "Passport Upload Test",
        "condition": "new",
        "variants": [{"color": "Black", "storage_gb": 128, "ram_gb": 8, "price_uzs": "1000000"}],
    }

    with TestClient(app) as client:
        product_response = client.post("/api/admin/products", json=product_payload)
        assert product_response.status_code == 201, product_response.text
        variant_id = product_response.json()["variants"][0]["id"]

        application_response = client.post(
            "/api/installment-applications",
            json={
                "variant_id": variant_id,
                "name": "Passport Test",
                "phone": "+998901234567",
                "address": "Test address",
            },
        )
        assert application_response.status_code == 201, application_response.text
        application_id = application_response.json()["id"]

        response = client.post(
            f"/api/installment-applications/{application_id}/documents/front",
            files={"file": ("front.jpg", front, "image/jpeg")},
        )
        assert response.status_code == 201, response.text
        back_response = client.post(
            f"/api/installment-applications/{application_id}/documents/back",
            files={"file": ("back.jpg", front, "image/jpeg")},
        )
        assert back_response.status_code == 404

        admin_list = client.get("/api/admin/installment-applications")
        assert admin_list.status_code == 200, admin_list.text
        application = next(row for row in admin_list.json() if row["id"] == application_id)
        assert application["passport_front_uploaded"] is True
        assert application["passport_back_uploaded"] is False

        downloaded = client.get(
            f"/api/admin/installment-applications/{application_id}/documents/front"
        )
        assert downloaded.status_code == 200, downloaded.text
        assert downloaded.content == front

        decision = client.post(
            f"/api/admin/installment-applications/{application_id}/decision",
            json={"status": "rejected", "down_payment_uzs": None, "admin_note": ""},
        )
        assert decision.status_code == 200, decision.text

        after_decision = client.get("/api/admin/installment-applications").json()
        application = next(row for row in after_decision if row["id"] == application_id)
        assert application["passport_front_uploaded"] is False
        assert application["passport_back_uploaded"] is False


def test_installment_decision_notification_uses_customer_chat(monkeypatch):
    from decimal import Decimal

    from app.main import notify_installment_customer

    monkeypatch.setattr(settings, "bot_token", "test-bot-token")
    calls = []

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"ok": True}

    def fake_post(url, json, timeout):
        calls.append({"url": url, "json": json, "timeout": timeout})
        return FakeResponse()

    monkeypatch.setattr("app.main.httpx.post", fake_post)
    assert notify_installment_customer(123456789, "approved", Decimal("1500000")) is True
    assert calls[0]["json"]["chat_id"] == 123456789
    assert "1 500 000 сум" in calls[0]["json"]["text"]

    assert notify_installment_customer(123456789, "rejected", None) is True
    assert "отказ" in calls[1]["json"]["text"].lower()


def test_new_installment_application_notifies_each_admin_with_passport(monkeypatch):
    from app.main import notify_installment_admins
    from app.models import Customer, Product, ProductVariant

    monkeypatch.setattr(settings, "bot_token", "test-bot-token")
    monkeypatch.setattr(settings, "admin_telegram_ids", "111,222")
    calls = []

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"ok": True}

    def fake_post(url, data, files, timeout):
        calls.append({"url": url, "data": data, "files": files, "timeout": timeout})
        return FakeResponse()

    monkeypatch.setattr("app.main.httpx.post", fake_post)
    customer = Customer(name="Test User", phone="+998901234567", address="Tashkent", telegram_id=987654321)
    product = Product(brand="Apple", model="iPhone Test")
    variant = ProductVariant(color="Black", storage_gb=256, ram_gb=8, price_uzs=1000000)
    sent = notify_installment_admins(
        42, customer, product, variant,
        {"id": 987654321, "username": "test_user", "first_name": "Test"},
        b"passport-image-bytes", "image/jpeg",
    )
    assert sent is True
    assert len(calls) == 2
    assert all(call["url"].endswith("/sendPhoto") for call in calls)
    assert {call["data"]["chat_id"] for call in calls} == {"111", "222"}
    assert all("@test_user" in call["data"]["caption"] for call in calls)
    assert all("987654321" in call["data"]["caption"] for call in calls)
    assert all(call["files"]["photo"][1] == b"passport-image-bytes" for call in calls)
