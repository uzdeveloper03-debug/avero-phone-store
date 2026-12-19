from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import Customer, InstallmentApplication, Order, Product, ProductVariant, TelegramUser


def list_products(db: Session, include_inactive: bool = False):
    query = select(Product)
    if not include_inactive:
        query = query.where(Product.is_active.is_(True))
    return db.scalars(query.order_by(Product.id.desc())).all()


def create_product(db: Session, payload):
    product = Product(
        brand=payload.brand, model=payload.model, description=payload.description,
        condition=payload.condition, seller_type=payload.seller_type, specifications=payload.specifications,
        image_url=payload.image_url,
        gallery_images=payload.gallery_images,
    )
    product.variants = [ProductVariant(**variant.model_dump()) for variant in payload.variants]
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def upsert_telegram_user(db: Session, user: dict):
    telegram_id = int(user["id"])
    record = db.get(TelegramUser, telegram_id)
    now = datetime.now(timezone.utc)
    if record is None:
        record = TelegramUser(
            telegram_id=telegram_id,
            username=user.get("username"),
            first_name=user.get("first_name"),
            last_name=user.get("last_name"),
            language_code=user.get("language_code"),
            preferred_language=user.get("preferred_language"),
            first_seen_at=now,
            last_seen_at=now,
        )
        db.add(record)
    else:
        record.username = user.get("username")
        record.first_name = user.get("first_name")
        record.last_name = user.get("last_name")
        record.language_code = user.get("language_code")
        if user.get("preferred_language") in {"ru", "uz"}:
            record.preferred_language = user.get("preferred_language")
        record.last_seen_at = now
    db.commit()
    return record


def customer_for(db, name, phone, address, telegram_id=None):
    customer = None
    if telegram_id is not None:
        customer = db.scalar(select(Customer).where(Customer.telegram_id == telegram_id))
    else:
        customer = db.scalar(select(Customer).where(Customer.phone == phone))
    if customer is None:
        customer = Customer(name=name, phone=phone, address=address, telegram_id=telegram_id)
        db.add(customer)
        db.flush()
    else:
        customer.name = name
        customer.phone = phone
        customer.address = address
        if telegram_id is not None:
            customer.telegram_id = telegram_id
    return customer


def create_order(db, variant_id, name, phone, address, telegram_id=None):
    variant = db.get(ProductVariant, variant_id)
    if variant is None:
        return None
    customer = customer_for(db, name, phone, address, telegram_id)
    product = db.get(Product, variant.product_id)
    discount = int(product.discount_percent or 0) if product else 0
    final_price = (Decimal(variant.price_uzs) * (Decimal(100 - discount) / Decimal(100))).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    order = Order(customer_id=customer.id, variant_id=variant.id, amount_uzs=final_price)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def create_application(db, variant_id, name, phone, address, telegram_id=None):
    variant = db.get(ProductVariant, variant_id)
    if variant is None:
        return None
    product = db.get(Product, variant.product_id)
    if product is None:
        return None
    if product.seller_type == "user":
        raise ValueError("Товары от пользователей нельзя приобрести в рассрочку. Выберите товар магазина AVERO.")
    customer = customer_for(db, name, phone, address, telegram_id)
    application = InstallmentApplication(customer_id=customer.id, variant_id=variant_id)
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


def decide_application(db, application_id, status, down_payment, note):
    application = db.get(InstallmentApplication, application_id)
    if application is None:
        return None
    if status == "approved" and (down_payment is None or down_payment <= 0):
        raise ValueError("Approval requires positive down payment")
    application.status = status
    application.down_payment_uzs = down_payment if status == "approved" else None
    application.admin_note = note
    db.commit()
    db.refresh(application)
    return application
