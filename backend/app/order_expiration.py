from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Order, Payment
from app.payments import fetch_tolovgo_status


def expire_overdue_orders(db: Session, now: datetime | None = None) -> int:
    """Expire unpaid orders older than one hour, verifying pending TolovGo payments first."""
    current = now or datetime.now(timezone.utc)
    cutoff = current - timedelta(hours=1)
    orders = db.scalars(
        select(Order)
        .where(
            Order.status == "awaiting_payment",
            Order.payment_status == "pending",
            Order.created_at <= cutoff,
        )
        .with_for_update(skip_locked=True)
    ).all()

    changed = 0
    for order in orders:
        payment = db.scalar(
            select(Payment)
            .where(Payment.order_id == order.id, Payment.status == "pending")
            .order_by(Payment.id.desc())
        )
        if payment is not None:
            try:
                verified = fetch_tolovgo_status(payment.provider_order_id)
            except HTTPException:
                # Never expire an order when TolovGo cannot be reached; retry next cycle.
                continue
            data = verified.get("data") if isinstance(verified.get("data"), dict) else {}
            provider_status = verified.get("status", data.get("status"))
            provider_amount = verified.get("amount", data.get("amount"))
            if provider_status == "paid":
                if provider_amount is not None:
                    try:
                        if int(provider_amount) != payment.amount_uzs:
                            continue
                    except (TypeError, ValueError):
                        continue
                payment.status = "paid"
                order.payment_status = "paid"
                order.status = "assembling"
                changed += 1
                continue

        if payment is not None:
            payment.status = "expired"
        order.payment_status = "expired"
        order.status = "expired"
        changed += 1

    if changed:
        db.commit()
    return changed
