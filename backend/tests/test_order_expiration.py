from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db import Base
from app.models import Customer, Order, Payment, Product, ProductVariant
from app.order_expiration import expire_overdue_orders


def make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return engine, Session(engine)


def make_order(db, created_at):
    customer = Customer(name="Test", phone="+998900000000", address="Tashkent")
    product = Product(brand="Apple", model="iPhone test", description="", condition="new")
    variant = ProductVariant(color="Black", storage_gb=128, ram_gb=8, price_uzs=Decimal("1000000"))
    product.variants.append(variant)
    db.add_all([customer, product])
    db.flush()
    order = Order(customer_id=customer.id, variant_id=variant.id, amount_uzs=Decimal("1000000"),
                  status="awaiting_payment", payment_status="pending", created_at=created_at)
    db.add(order)
    db.commit()
    return order


def test_unpaid_order_without_payment_expires_after_one_hour():
    engine, db = make_session()
    try:
        now = datetime.now(timezone.utc)
        order = make_order(db, now - timedelta(hours=1, seconds=1))
        assert expire_overdue_orders(db, now) == 1
        db.refresh(order)
        assert order.status == "expired"
        assert order.payment_status == "expired"
    finally:
        db.close()
        engine.dispose()


def test_recent_unpaid_order_is_not_expired():
    engine, db = make_session()
    try:
        now = datetime.now(timezone.utc)
        order = make_order(db, now - timedelta(minutes=59))
        assert expire_overdue_orders(db, now) == 0
        db.refresh(order)
        assert order.status == "awaiting_payment"
        assert order.payment_status == "pending"
    finally:
        db.close()
        engine.dispose()


def test_paid_tolovgo_payment_is_preserved(monkeypatch):
    engine, db = make_session()
    try:
        now = datetime.now(timezone.utc)
        order = make_order(db, now - timedelta(hours=2))
        payment = Payment(order_id=order.id, provider_order_id="provider-123", amount_uzs=1000000,
                          status="pending", pay_url="https://pay.example/test")
        db.add(payment)
        db.commit()
        monkeypatch.setattr(
            "app.order_expiration.fetch_tolovgo_status",
            lambda provider_order_id: {"status": "paid", "amount": 1000000},
        )
        assert expire_overdue_orders(db, now) == 1
        db.refresh(order)
        db.refresh(payment)
        assert order.status == "assembling"
        assert order.payment_status == "paid"
        assert payment.status == "paid"
    finally:
        db.close()
        engine.dispose()
