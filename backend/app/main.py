import asyncio
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import re
from urllib.parse import urlsplit
import base64
import secrets
import json

import httpx
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from fastapi import BackgroundTasks, Depends, FastAPI, File, Form, Header, HTTPException, Request, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app import models  # noqa: F401
from app.core.config import get_settings
from app.db import Base, engine, get_db, SessionLocal
from app.models import BotAsset, BotSetting, Customer, InstallmentApplication, InstallmentDocument, Order, Payment, Product, ProductPhoto, ProductVariant, TelegramUser
from app.payments import amount_to_uzs, create_checkout, fetch_tolovgo_status, verify_tolovgo_event, verify_tolovgo_signature
from app.schemas import ApplicationDecision, CheckoutIn, InstallmentIn, ProductActiveUpdate, ProductDiscountUpdate, ProductFeaturedUpdate, ProductCreate, ProductOut, ProductUpdate, TelegramUserIn, LanguagePreferenceIn
from app.security import require_admin, require_telegram_user
from app.services import create_application, create_order, create_product, decide_application, list_products, upsert_telegram_user
from app.order_expiration import expire_overdue_orders

settings = get_settings()
app = FastAPI(title="AVERO Phone Store API", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(set(settings.cors_origin_list + ["https://avero-miniapp-production.up.railway.app"])),
    allow_origin_regex=r"https://[a-zA-Z0-9-]+\.up\.railway\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def passport_cipher() -> AESGCM:
    try:
        key = base64.urlsafe_b64decode(settings.passport_encryption_key.encode("ascii"))
    except (ValueError, UnicodeEncodeError):
        key = b""
    if len(key) != 32:
        raise HTTPException(503, "Passport document encryption is not configured")
    return AESGCM(key)


@app.on_event("startup")
def dev_schema():
    if settings.app_env == "development":
        Base.metadata.create_all(bind=engine)


_order_expiration_task: asyncio.Task | None = None


async def order_expiration_worker() -> None:
    """Expire unpaid orders in the background; provider failures are retried next cycle."""
    while True:
        try:
            with SessionLocal() as db:
                expire_overdue_orders(db)
        except Exception as exc:
            print(f"Unpaid-order expiration check failed: {type(exc).__name__}")
        await asyncio.sleep(60)


@app.on_event("startup")
async def start_order_expiration_worker() -> None:
    global _order_expiration_task
    _order_expiration_task = asyncio.create_task(order_expiration_worker())


@app.on_event("shutdown")
async def stop_order_expiration_worker() -> None:
    if _order_expiration_task is not None:
        _order_expiration_task.cancel()
        try:
            await _order_expiration_task
        except asyncio.CancelledError:
            pass


@app.on_event("startup")
def ensure_preferred_language_column():
    # Safe additive migration for existing production and local databases.
    with engine.begin() as connection:
        if connection.dialect.name == "postgresql":
            connection.execute(text("ALTER TABLE telegram_users ADD COLUMN IF NOT EXISTS preferred_language VARCHAR(2)"))
        elif connection.dialect.name == "sqlite":
            columns = {column["name"] for column in __import__("sqlalchemy").inspect(connection).get_columns("telegram_users")}
            if "preferred_language" not in columns:
                connection.execute(text("ALTER TABLE telegram_users ADD COLUMN preferred_language VARCHAR(2)"))


@app.on_event("startup")
def ensure_iphone_17_pro_max_colors():
    """Backfill the three official color variants for the existing iPhone 17 Pro Max."""
    from app.db import SessionLocal
    with SessionLocal() as db:
        products = db.scalars(select(Product).where(
            Product.brand.ilike("apple"),
            Product.model.ilike("%iphone 17 pro max%"),
        )).all()
        for product in products:
            black_variants = [v for v in product.variants if v.color.strip().lower() == "black"]
            existing = {
                (v.color.strip().lower(), v.storage_gb, v.ram_gb)
                for v in product.variants
            }
            for base in black_variants:
                for color in ("Deep Blue", "Silver", "Cosmic Orange"):
                    key = (color.lower(), base.storage_gb, base.ram_gb)
                    if key not in existing:
                        product.variants.append(ProductVariant(
                            color=color,
                            storage_gb=base.storage_gb,
                            ram_gb=base.ram_gb,
                            price_uzs=base.price_uzs,
                        ))
                        existing.add(key)
        db.commit()


@app.on_event("startup")
def ensure_missing_iphone_pro_models():
    """Create or correct iPhone Pro variants with explicit Uzbekistan retail reference prices."""
    from app.db import SessionLocal

    # AVERO retail prices in UZS: target is 100,000-200,000 below comparable local market offers.
    # Each storage tier is explicit; never infer a price from a neighboring capacity.
    # Market checks: OpenShop, Onoff, DNS, Uzum, Olcha, Mediapark, Chakana and iSpace (Dec 17, 2026).
    # Listings marked used/refurbished (including Macbro Verified A/B/C) are excluded.
    models_to_add = [
        {
            "model": "iPhone 16 Pro",
            "colors": ["Black Titanium", "White Titanium", "Natural Titanium", "Desert Titanium"],
            "prices": {128: 13149000, 256: 14301000, 512: 15402000, 1024: 21260000},
            "storage": [128, 256, 512, 1024], "display": "6.3 дюйма, 2622 × 1206",
            "chipset": "Apple A18 Pro", "cpu": "6 ядер", "gpu": "6 ядер",
            "rear_camera": "48 МП Fusion + 48 МП сверхширокоугольная + 12 МП телефото, 5× оптический зум",
            "battery_mah": "3582", "weight_g": "199",
        },
        {
            "model": "iPhone 15 Pro",
            "colors": ["Black Titanium", "White Titanium", "Blue Titanium", "Natural Titanium"],
            "prices": {128: 12416000, 256: 12040000, 512: 16186000, 1024: 24810000},
            "storage": [128, 256, 512, 1024], "display": "6.1 дюйма, 2556 × 1179",
            "chipset": "Apple A17 Pro", "cpu": "6 ядер", "gpu": "6 ядер",
            "rear_camera": "48 МП основная + 12 МП сверхширокоугольная + 12 МП телефото, 3× оптический зум",
            "battery_mah": "3274", "weight_g": "187",
        },
        {
            "model": "iPhone 15 Pro Max",
            "colors": ["Black Titanium", "White Titanium", "Blue Titanium", "Natural Titanium"],
            "prices": {256: 14929000, 512: 15840000, 1024: 17999000},
            "storage": [256, 512, 1024], "display": "6.7 дюйма, 2796 × 1290",
            "chipset": "Apple A17 Pro", "cpu": "6 ядер", "gpu": "6 ядер",
            "rear_camera": "48 МП основная + 12 МП сверхширокоугольная + 12 МП телефото, 5× оптический зум",
            "battery_mah": "4441", "weight_g": "221",
        },
    ]
    common_specs = {
        "battery_health": "100", "display_tech": "Super Retina XDR OLED",
        "refresh_rate": "ProMotion, адаптивная частота до 120 Гц",
        "front_camera": "12 МП TrueDepth, автофокус",
        "video": "4K до 60 кадров/с, Dolby Vision HDR",
        "charging": "USB-C, быстрая зарядка",
        "wireless_charging": "MagSafe до 15 Вт, Qi2",
        "os": "iOS", "protection": "IP68",
        "connectivity": "5G, Wi-Fi 6E, Bluetooth 5.3, NFC, USB-C",
        "sim": "nano-SIM + eSIM (зависит от региона)",
        "extras": "Face ID, Action Button, Dynamic Island",
    }
    with SessionLocal() as db:
        existing = db.scalars(select(Product)).all()
        for spec in models_to_add:
            product = next((
                p for p in existing
                if p.brand.lower() == "apple" and p.model.strip().lower() == spec["model"].lower()
            ), None)
            if product is None:
                product = Product(
                    brand="Apple", model=spec["model"],
                    description=f'{spec["model"]} — смартфон Apple с чипом {spec["chipset"]}, дисплеем ProMotion 120 Гц и профессиональной системой камер.',
                    specifications={}, condition="new", is_active=True,
                    gallery_images=[], variants=[],
                )
                db.add(product)
                db.flush()

            product.specifications = {
                **common_specs, "chipset": spec["chipset"], "cpu": spec["cpu"],
                "gpu": spec["gpu"], "display": spec["display"],
                "rear_camera": spec["rear_camera"], "battery_mah": spec["battery_mah"],
                "weight_g": spec["weight_g"],
            }
            existing_variants = {
                (v.color.strip().lower(), v.storage_gb, v.ram_gb): v
                for v in product.variants
            }
            for storage in spec["storage"]:
                for color in spec["colors"]:
                    key = (color.lower(), storage, 8)
                    variant = existing_variants.get(key)
                    if variant is None:
                        variant = ProductVariant(
                            color=color, storage_gb=storage, ram_gb=8,
                            price_uzs=spec["prices"][storage],
                        )
                        product.variants.append(variant)
                        existing_variants[key] = variant
                    else:
                        # Fix already-seeded rows too, including the 1 TB = 512 GB price bug.
                        variant.price_uzs = spec["prices"][storage]
        db.commit()


@app.get("/health")
def health():
    return {"status": "ok", "service": "avero-api"}


def read_bot_settings(db: Session) -> dict[str, str]:
    rows = db.scalars(select(BotSetting)).all()
    values = {row.key: row.value for row in rows}
    return {"sell_phone_url": values.get("sell_phone_url", ""), "support_username": values.get("support_username", ""), "hero_title": values.get("hero_title", "Технологии ближе"), "hero_subtitle": values.get("hero_subtitle", "Выбирай свой следующий смартфон"), "announcement_text": values.get("announcement_text", "")}


@app.get("/api/internal/bot-settings")
def internal_bot_settings(db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    return read_bot_settings(db)


broadcast_jobs: dict[str, dict] = {}


async def run_broadcast_job(
    job_id: str,
    recipients: list[int],
    message_text: str,
    keyboard: dict | None,
    payload: bytes,
    mime: str,
    filename: str,
    bot_token: str,
) -> None:
    job = broadcast_jobs[job_id]
    job["status"] = "sending"
    method = (
        "sendPhoto" if mime.startswith("image/") and mime != "image/gif"
        else "sendAnimation" if mime == "image/gif"
        else "sendVideo" if mime.startswith("video/")
        else "sendMessage"
    )
    field = {"sendPhoto": "photo", "sendAnimation": "animation", "sendVideo": "video"}.get(method)
    timeout = httpx.Timeout(25.0, connect=10.0)
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            reusable_file_id = None
            for telegram_id in recipients:
                data = {"chat_id": str(telegram_id)}
                data["text" if method == "sendMessage" else "caption"] = message_text
                if keyboard:
                    import json
                    data["reply_markup"] = json.dumps(keyboard, ensure_ascii=False)
                try:
                    if field and reusable_file_id:
                        data[field] = reusable_file_id
                        response = await client.post(
                            f"https://api.telegram.org/bot{bot_token}/{method}", json=data
                        )
                    elif field:
                        response = await client.post(
                            f"https://api.telegram.org/bot{bot_token}/{method}",
                            data=data,
                            files={field: (filename or "broadcast", payload, mime)},
                        )
                    else:
                        response = await client.post(
                            f"https://api.telegram.org/bot{bot_token}/{method}", json=data
                        )
                    result = response.json()
                    if response.is_success and result.get("ok"):
                        job["sent"] += 1
                        if field and not reusable_file_id:
                            media_result = (result.get("result") or {}).get(field)
                            # Telegram returns photo as a list of PhotoSize objects,
                            # but animation/video as a single object.
                            if isinstance(media_result, list):
                                media_result = media_result[-1] if media_result else None
                            if isinstance(media_result, dict):
                                reusable_file_id = media_result.get("file_id")
                    else:
                        job["failed"] += 1
                        description = str(result.get("description") or "Telegram API error")
                        if "blocked by the user" in description.lower() or "bot was blocked" in description.lower():
                            job["blocked"] += 1
                        if len(job["details"]) < 8:
                            job["details"].append({"telegram_id": telegram_id, "reason": description[:180]})
                except (httpx.HTTPError, ValueError) as exc:
                    job["failed"] += 1
                    if len(job["details"]) < 8:
                        job["details"].append({"telegram_id": telegram_id, "reason": type(exc).__name__})
                job["processed"] = job["sent"] + job["failed"]
        job["status"] = "completed"
    except Exception as exc:
        job["status"] = "failed"
        job["error"] = type(exc).__name__


@app.post("/api/admin/broadcast", status_code=202)
async def admin_broadcast(
    background_tasks: BackgroundTasks,
    text: str = Form(default=""),
    button_text: str = Form(default=""),
    button_url: str = Form(default=""),
    file: UploadFile | None = File(default=None),
    test_only: bool = Form(default=False),
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin),
):
    """Queue a campaign and return immediately so large audiences cannot time out the Mini App."""
    message_text = text.strip()
    label = button_text.strip()
    target_url = button_url.strip()
    if not message_text and file is None:
        raise HTTPException(422, "Добавьте текст или медиафайл")
    if file is not None and file.content_type not in {
        "image/jpeg", "image/png", "image/webp", "video/mp4", "video/quicktime", "image/gif"
    }:
        raise HTTPException(415, "Поддерживаются JPG, PNG, WEBP, GIF и MP4")
    if file is not None and not message_text:
        raise HTTPException(422, "Добавьте подпись к фото, GIF или видео")
    if len(message_text) > (1024 if file else 4096):
        raise HTTPException(422, "Слишком длинный текст рассылки")
    keyboard = None
    if label or target_url:
        parsed = urlsplit(target_url)
        if not label or len(label) > 64 or parsed.scheme != "https" or not parsed.hostname:
            raise HTTPException(422, "Для кнопки укажите название и корректную HTTPS-ссылку")
        keyboard = {"inline_keyboard": [[{"text": label, "url": target_url}]]}
    if not settings.bot_token:
        raise HTTPException(503, "Telegram BOT_TOKEN не настроен на API")
    # Include configured administrators even if they are not present in the
    # customer audience table, so the sender also receives the campaign.
    current_admin_id = admin.get("id") if isinstance(admin.get("id"), int) and admin.get("id") > 0 else None
    if test_only:
        test_recipient = current_admin_id or (settings.admin_ids[0] if settings.admin_ids else None)
        if not test_recipient:
            raise HTTPException(503, "Не удалось определить Telegram ID администратора для теста")
        recipients = [test_recipient]
    else:
        audience = set(db.scalars(select(TelegramUser.telegram_id)).all())
        audience.update(settings.admin_ids)
        if current_admin_id:
            audience.add(current_admin_id)
        recipients = sorted(audience)
    payload = await file.read(20 * 1024 * 1024 + 1) if file else b""
    if file and len(payload) > 20 * 1024 * 1024:
        raise HTTPException(413, "Максимальный размер файла — 20 МБ")
    job_id = secrets.token_urlsafe(18)
    broadcast_jobs[job_id] = {
        "job_id": job_id, "status": "queued", "total": len(recipients),
        "processed": 0, "sent": 0, "failed": 0, "blocked": 0,
        "details": [], "error": None, "created_at": datetime.now(timezone.utc).isoformat(),
        "message_preview": message_text[:240], "media_type": file.content_type if file else "text",
        "test_only": test_only, "history_saved": False,
    }
    background_tasks.add_task(
        run_broadcast_job, job_id, recipients, message_text, keyboard, payload,
        file.content_type if file else "", file.filename if file else "broadcast",
        settings.bot_token,
    )
    return {"job_id": job_id, **broadcast_jobs[job_id]}


@app.get("/api/admin/broadcast/{job_id}")
def admin_broadcast_status(job_id: str, db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    job = broadcast_jobs.get(job_id)
    if job is None:
        raise HTTPException(404, "Рассылка не найдена или сервер был перезапущен")
    if job.get("status") == "completed" and not job.get("history_saved"):
        row = db.scalar(select(BotSetting).where(BotSetting.key == "broadcast_history"))
        try:
            history = json.loads(row.value) if row and row.value else []
        except (TypeError, ValueError):
            history = []
        history.insert(0, {"job_id": job_id, "created_at": job.get("created_at"),
            "message": job.get("message_preview", ""), "media_type": job.get("media_type", "text"),
            "test_only": job.get("test_only", False), "total": job.get("total", 0),
            "sent": job.get("sent", 0), "failed": job.get("failed", 0), "blocked": job.get("blocked", 0)})
        history = history[:30]
        if row is None:
            db.add(BotSetting(key="broadcast_history", value=json.dumps(history, ensure_ascii=False)))
        else:
            row.value = json.dumps(history, ensure_ascii=False)
        db.commit()
        job["history_saved"] = True
    return job


@app.get("/api/admin/broadcast-history")
def admin_broadcast_history(db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    row = db.scalar(select(BotSetting).where(BotSetting.key == "broadcast_history"))
    if not row or not row.value:
        return []
    try:
        return json.loads(row.value)
    except (TypeError, ValueError):
        return []


@app.get("/api/admin/statistics")
def admin_statistics(db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    """Live Telegram audience statistics from users registered through /start or Mini App."""
    now = datetime.now(timezone.utc)
    day_ago = now - timedelta(days=1)
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    total = db.scalar(select(func.count()).select_from(TelegramUser)) or 0
    active_today = db.scalar(select(func.count()).select_from(TelegramUser).where(TelegramUser.last_seen_at >= day_ago)) or 0
    active_7d = db.scalar(select(func.count()).select_from(TelegramUser).where(TelegramUser.last_seen_at >= week_ago)) or 0
    new_today = db.scalar(select(func.count()).select_from(TelegramUser).where(TelegramUser.first_seen_at >= day_ago)) or 0
    new_7d = db.scalar(select(func.count()).select_from(TelegramUser).where(TelegramUser.first_seen_at >= week_ago)) or 0
    new_30d = db.scalar(select(func.count()).select_from(TelegramUser).where(TelegramUser.first_seen_at >= month_ago)) or 0

    language_rows = db.execute(
        select(TelegramUser.language_code, func.count())
        .group_by(TelegramUser.language_code)
        .order_by(func.count().desc())
    ).all()
    languages = [
        {"language": (language or "не указан"), "count": count}
        for language, count in language_rows
    ]

    daily = []
    for offset in range(6, -1, -1):
        start = (now - timedelta(days=offset)).replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        count = db.scalar(select(func.count()).select_from(TelegramUser).where(
            TelegramUser.first_seen_at >= start,
            TelegramUser.first_seen_at < end,
        )) or 0
        daily.append({"date": start.date().isoformat(), "count": count})

    paid_orders = db.scalar(select(func.count()).select_from(Order).where(Order.payment_status == "paid")) or 0
    revenue = db.scalar(select(func.coalesce(func.sum(Order.amount_uzs), 0)).where(Order.payment_status == "paid")) or 0
    average_check = (Decimal(revenue) / paid_orders) if paid_orders else Decimal("0")

    return {
        "paid_orders": paid_orders, "revenue_uzs": str(revenue),
        "average_check_uzs": str(average_check.quantize(Decimal("1"))),
        "total_users": total,
        "active_24h": active_today,
        "active_7d": active_7d,
        "new_today": new_today,
        "new_7d": new_7d,
        "new_30d": new_30d,
        "languages": languages,
        "daily_registrations": daily,
        "updated_at": now.isoformat(),
    }


@app.get("/api/admin/bot-settings")
def admin_bot_settings(db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    return read_bot_settings(db)


@app.patch("/api/admin/bot-settings")
def update_admin_bot_settings(payload: dict, db: Session = Depends(get_db),
                              admin: dict = Depends(require_admin)):
    sell_url = str(payload.get("sell_phone_url", "")).strip()
    support_username = str(payload.get("support_username", "")).strip().lstrip("@")
    if sell_url:
        parsed = urlsplit(sell_url)
        if (parsed.scheme not in {"https", "http"} or not parsed.hostname
                or "." not in parsed.hostname or any(ch.isspace() for ch in sell_url)):
            raise HTTPException(422, "Укажите полную ссылку, например https://example.com/sell")
    if support_username and not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{4,31}", support_username):
        raise HTTPException(422, "Укажите корректный Telegram username (5–32 символа, без @)")
    hero_title = str(payload.get("hero_title", "Технологии ближе")).strip()
    hero_subtitle = str(payload.get("hero_subtitle", "Выбирай свой следующий смартфон")).strip()
    announcement_text = str(payload.get("announcement_text", "")).strip()
    if len(hero_title) > 70 or len(hero_subtitle) > 120 or len(announcement_text) > 180:
        raise HTTPException(422, "Текст главной страницы слишком длинный")
    values = {"sell_phone_url": sell_url, "support_username": support_username, "hero_title": hero_title, "hero_subtitle": hero_subtitle, "announcement_text": announcement_text}
    for key, value in values.items():
        row = db.scalar(select(BotSetting).where(BotSetting.key == key))
        if row is None:
            db.add(BotSetting(key=key, value=value))
        else:
            row.value = value
    db.commit()
    return values


@app.get("/api/internal/start-banner")
def get_start_banner(db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    asset = db.scalar(select(BotAsset).where(BotAsset.name == "start_banner"))
    if asset is None:
        raise HTTPException(404, "Start banner has not been uploaded yet")
    return Response(
        content=asset.data,
        media_type=asset.mime_type,
        headers={"Cache-Control": "private, max-age=300"},
    )


@app.post("/api/internal/start-banner")
async def upload_start_banner(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin),
):
    allowed = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(415, "Загрузите JPG, PNG или WEBP")
    data = await file.read(8 * 1024 * 1024 + 1)
    if len(data) > 8 * 1024 * 1024:
        raise HTTPException(413, "Максимальный размер баннера — 8 МБ")
    valid = {
        "image/jpeg": data[:3] == bytes([0xFF, 0xD8, 0xFF]),
        "image/png": data[:8] == bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]),
        "image/webp": len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP",
    }
    if not valid.get(file.content_type, False):
        raise HTTPException(415, "Файл не соответствует формату изображения")
    asset = db.scalar(select(BotAsset).where(BotAsset.name == "start_banner"))
    if asset is None:
        asset = BotAsset(name="start_banner", mime_type=file.content_type, data=data)
        db.add(asset)
    else:
        asset.mime_type = file.content_type
        asset.data = data
    db.commit()
    return {"saved": True, "name": asset.name, "size_bytes": len(data)}


@app.get("/api/me")
def me(db: Session = Depends(get_db), telegram_user: dict = Depends(require_telegram_user)):
    record = upsert_telegram_user(db, telegram_user)
    return {
        "telegram_id": record.telegram_id,
        "username": record.username,
        "first_name": record.first_name,
        "last_name": record.last_name,
        "language_code": record.language_code,
        "preferred_language": record.preferred_language,
    }


@app.patch("/api/me/language")
def update_my_language(
    payload: LanguagePreferenceIn,
    db: Session = Depends(get_db),
    telegram_user: dict = Depends(require_telegram_user),
):
    record = upsert_telegram_user(db, {**telegram_user, "preferred_language": payload.preferred_language})
    return {"preferred_language": record.preferred_language}


@app.get("/api/internal/telegram-users/{telegram_id}")
def get_internal_telegram_user(
    telegram_id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin),
):
    record = db.get(TelegramUser, telegram_id)
    return {"telegram_id": telegram_id, "preferred_language": record.preferred_language if record else None}


@app.post("/api/internal/telegram-users")
def register_telegram_user(
    payload: TelegramUserIn,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin),
):
    record = upsert_telegram_user(db, payload.model_dump())
    return {"telegram_id": record.telegram_id, "registered": True}


@app.get("/api/products", response_model=list[ProductOut])
def products(db: Session = Depends(get_db)):
    return list_products(db)


@app.get("/api/my/orders")
def my_orders(db: Session = Depends(get_db),
              telegram_user: dict = Depends(require_telegram_user)):
    customer = db.scalar(select(Customer).where(Customer.telegram_id == int(telegram_user["id"])))
    if customer is None:
        return []
    rows = db.execute(
        select(Order, ProductVariant, Product)
        .join(ProductVariant, Order.variant_id == ProductVariant.id)
        .join(Product, ProductVariant.product_id == Product.id)
        .where(Order.customer_id == customer.id, Order.status != "expired")
        .order_by(Order.id.desc())
        .limit(100)
    ).all()
    return [
        {
            "id": order.id,
            "amount_uzs": str(order.amount_uzs),
            "status": order.status,
            "payment_status": order.payment_status,
            "brand": product.brand,
            "model": product.model,
            "image_url": product.image_url,
            "color": variant.color,
            "storage_gb": variant.storage_gb,
            "ram_gb": variant.ram_gb,
        }
        for order, variant, product in rows
    ]


@app.get("/api/admin/products")
def admin_products(db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    products = db.scalars(select(Product).order_by(Product.id.desc())).all()
    return [
        {
            "id": product.id, "brand": product.brand, "model": product.model,
            "description": product.description, "specifications": product.specifications or {}, "condition": product.condition,
            "image_url": product.image_url, "gallery_images": product.gallery_images or [], "is_active": product.is_active,
            "discount_percent": product.discount_percent or 0, "is_featured": product.is_featured or False, "seller_type": product.seller_type or "store",
            "variants": [
                {
                    "id": variant.id, "color": variant.color,
                    "storage_gb": variant.storage_gb, "ram_gb": variant.ram_gb,
                    "price_uzs": str(variant.price_uzs),
                }
                for variant in product.variants
            ],
        }
        for product in products
    ]


@app.patch("/api/admin/products/{product_id}", response_model=ProductOut)
def admin_update_product(
    product_id: int, payload: ProductUpdate, db: Session = Depends(get_db),
    admin: dict = Depends(require_admin),
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(404, "Product not found")
    submitted_ids = {item.id for item in payload.variants if item.id is not None}
    existing_ids = {variant.id for variant in product.variants}
    if not submitted_ids.issubset(existing_ids):
        raise HTTPException(422, "Variant does not belong to this product")
    for variant in list(product.variants):
        if variant.id not in submitted_ids:
            in_use = db.scalar(select(Order.id).where(Order.variant_id == variant.id).limit(1))
            installment_in_use = db.scalar(select(InstallmentApplication.id).where(
                InstallmentApplication.variant_id == variant.id
            ).limit(1))
            if in_use or installment_in_use:
                raise HTTPException(409, f"Нельзя удалить вариант #{variant.id}: он связан с заказом или заявкой")
            db.delete(variant)
    product.brand = payload.brand
    product.model = payload.model
    product.description = payload.description
    product.specifications = payload.specifications
    product.condition = payload.condition
    product.seller_type = payload.seller_type
    for item in payload.variants:
        values = item.model_dump(exclude={"id"})
        if item.id is None:
            product.variants.append(ProductVariant(**values))
        else:
            variant = next(v for v in product.variants if v.id == item.id)
            for key, value in values.items():
                setattr(variant, key, value)
    db.commit()
    db.refresh(product)
    return product


@app.delete("/api/admin/products/{product_id}")
def admin_delete_product(
    product_id: int, db: Session = Depends(get_db), admin: dict = Depends(require_admin),
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(404, "Товар не найден")
    variant_ids = [variant.id for variant in product.variants]
    if variant_ids:
        linked_order = db.scalar(select(Order.id).where(Order.variant_id.in_(variant_ids)).limit(1))
        linked_application = db.scalar(select(InstallmentApplication.id).where(
            InstallmentApplication.variant_id.in_(variant_ids)
        ).limit(1))
        if linked_order or linked_application:
            raise HTTPException(
                409,
                "Нельзя удалить товар: один или несколько его вариантов связаны с заказами или заявками. Скрыть товар можно без потери истории.",
            )
    db.delete(product)
    db.commit()
    return {"id": product_id, "deleted": True}


@app.post("/api/admin/products/{product_id}/photos")
async def admin_upload_product_photo(
    product_id: int, file: UploadFile = File(...), slot: str = "main",
    db: Session = Depends(get_db), admin: dict = Depends(require_admin),
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(404, "Product not found")
    if slot not in {"main", "gallery"}:
        raise HTTPException(422, "slot must be main or gallery")
    if slot == "gallery":
        current_gallery = list(product.gallery_images or [])
        current_count = len(current_gallery) if current_gallery else (1 if product.image_url else 0)
        if current_count >= 5:
            raise HTTPException(409, "Для товара уже загружено максимальное количество фотографий — 5")
    allowed = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(415, "Загрузите JPG, PNG или WEBP")
    data = await file.read(8 * 1024 * 1024 + 1)
    if len(data) > 8 * 1024 * 1024:
        raise HTTPException(413, "Максимальный размер фото — 8 МБ")
    signatures = {
        "image/jpeg": data[:3] == bytes([0xFF, 0xD8, 0xFF]),
        "image/png": data[:8] == bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]),
        "image/webp": len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP",
    }
    if not signatures.get(file.content_type, False):
        raise HTTPException(415, "Файл не соответствует формату изображения")
    photo = ProductPhoto(product_id=product.id, mime_type=file.content_type, data=data)
    db.add(photo)
    db.flush()
    photo_base = settings.public_api_url.rstrip("/") or "https://avero-api-production-776f8545.up.railway.app"
    photo_url = f"{photo_base}/api/product-photos/{photo.id}"
    if slot == "main":
        product.image_url = photo_url
        product.gallery_images = [photo_url]
    else:
        product.gallery_images = list(product.gallery_images or [])
        if not product.gallery_images and product.image_url:
            product.gallery_images.append(product.image_url)
        if len(product.gallery_images) >= 5:
            db.delete(photo)
            db.rollback()
            raise HTTPException(409, "Для товара уже загружено максимальное количество фотографий — 5")
        product.gallery_images.append(photo_url)
        if not product.image_url:
            product.image_url = photo_url
    db.commit()
    return {"id": photo.id, "url": photo_url, "slot": slot}


@app.get("/api/product-photos/{photo_id}")
def get_product_photo(photo_id: int, db: Session = Depends(get_db)):
    photo = db.get(ProductPhoto, photo_id)
    if photo is None:
        raise HTTPException(404, "Photo not found")
    return Response(content=photo.data, media_type=photo.mime_type,
                     headers={"Cache-Control": "public, max-age=31536000, immutable"})


@app.patch("/api/admin/products/{product_id}/discount")
def admin_product_discount(
    product_id: int, payload: ProductDiscountUpdate, db: Session = Depends(get_db),
    admin: dict = Depends(require_admin),
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(404, "Товар не найден")
    product.discount_percent = payload.discount_percent
    db.commit()
    return {"id": product.id, "discount_percent": product.discount_percent}


@app.patch("/api/admin/products/{product_id}/featured")
def admin_product_featured(product_id: int, payload: ProductFeaturedUpdate, db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    product = db.get(Product, product_id)
    if product is None: raise HTTPException(404, "Товар не найден")
    product.is_featured = payload.is_featured
    db.commit()
    return {"id": product.id, "is_featured": product.is_featured}


@app.patch("/api/admin/products/{product_id}/active")
def admin_product_active(
    product_id: int, payload: ProductActiveUpdate, db: Session = Depends(get_db),
    admin: dict = Depends(require_admin),
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(404, "Product not found")
    product.is_active = payload.is_active
    db.commit()
    return {"id": product.id, "is_active": product.is_active}


@app.post("/api/admin/products", response_model=ProductOut, status_code=201)
def admin_product(payload: ProductCreate, db: Session = Depends(get_db),
                  admin: dict = Depends(require_admin)):
    return create_product(db, payload)


@app.post("/api/orders", status_code=201)
def order(payload: CheckoutIn, db: Session = Depends(get_db),
          telegram_user: dict = Depends(require_telegram_user)):
    created = create_order(db, **payload.model_dump(), telegram_id=int(telegram_user["id"]))
    if created is None:
        raise HTTPException(404, "Variant not found")
    return {"id": created.id, "status": created.status,
            "payment_status": created.payment_status, "amount_uzs": str(created.amount_uzs)}


@app.post("/api/orders/{order_id}/tolovgo", status_code=201)
def start_tolovgo_payment(
    order_id: int, db: Session = Depends(get_db),
    telegram_user: dict = Depends(require_telegram_user),
):
    order_record = db.get(Order, order_id)
    if order_record is None:
        raise HTTPException(404, "Order not found")
    customer = db.get(Customer, order_record.customer_id)
    if customer is None or customer.telegram_id != int(telegram_user["id"]):
        raise HTTPException(404, "Order not found")
    if order_record.status == "expired" or order_record.payment_status == "expired":
        raise HTTPException(409, "Order payment window has expired")
    if order_record.payment_status == "paid":
        raise HTTPException(409, "Order is already paid")
    existing = db.scalar(select(Payment).where(
        Payment.order_id == order_id, Payment.status == "pending"
    ))
    if existing:
        return {"payment_id": existing.id, "pay_url": existing.pay_url, "status": existing.status}
    try:
        amount = amount_to_uzs(Decimal(order_record.amount_uzs))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    provider = create_checkout(amount, order_record.id)
    payment = Payment(order_id=order_record.id, provider_order_id=str(provider["order_id"]),
                      amount_uzs=amount, pay_url=provider["pay_url"], status="pending")
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return {"payment_id": payment.id, "pay_url": payment.pay_url, "status": payment.status}


@app.get("/api/orders/{order_id}/payment")
def order_payment_status(
    order_id: int, db: Session = Depends(get_db),
    telegram_user: dict = Depends(require_telegram_user),
):
    order_record = db.get(Order, order_id)
    if order_record is None:
        raise HTTPException(404, "Order not found")
    customer = db.get(Customer, order_record.customer_id)
    if customer is None or customer.telegram_id != int(telegram_user["id"]):
        raise HTTPException(404, "Order not found")
    payment = db.scalar(select(Payment).where(Payment.order_id == order_id)
                        .order_by(Payment.id.desc()))
    return {"order_id": order_id, "order_status": order_record.status,
            "payment_status": order_record.payment_status,
            "provider_status": payment.status if payment else None}


@app.get("/api/payments/tolovgo/callback")
def tolovgo_callback(
    request: Request, status: str, order_id: str, amount: int, note: str = "",
    x_rox_event: str = Header(default=""),
    x_rox_timestamp: str = Header(default=""), x_rox_signature: str = Header(default=""),
    db: Session = Depends(get_db),
):
    if not verify_tolovgo_event(x_rox_event, status):
        raise HTTPException(401, "Invalid TolovGo callback event")
    if not verify_tolovgo_signature(request.url.query, x_rox_timestamp, x_rox_signature,
                                    settings.tolovgo_webhook_secret):
        raise HTTPException(401, "Invalid TolovGo callback signature")
    payment = db.scalar(select(Payment).where(Payment.provider_order_id == order_id))
    if payment is None:
        raise HTTPException(404, "Payment not found")
    if amount != payment.amount_uzs:
        raise HTTPException(409, "Payment amount mismatch")
    if status != "paid":
        if status in {"expired", "cancelled", "refunded"}:
            payment.status = status
            db.commit()
        return {"ok": True, "status": payment.status}
    verified = fetch_tolovgo_status(order_id)
    verified_data = verified.get("data") if isinstance(verified.get("data"), dict) else {}
    provider_status = verified.get("status", verified_data.get("status"))
    provider_amount = verified.get("amount", verified_data.get("amount"))
    if provider_status != "paid":
        raise HTTPException(409, "TolovGo has not confirmed this payment")
    if provider_amount is not None and int(provider_amount) != payment.amount_uzs:
        raise HTTPException(409, "TolovGo verified amount mismatch")
    payment.status = "paid"
    order_record = db.get(Order, payment.order_id)
    order_record.payment_status = "paid"
    order_record.status = "assembling"
    db.commit()
    return {"ok": True, "status": "paid", "order_id": order_record.id}


@app.post("/api/installment-applications", status_code=201)
def installment(payload: InstallmentIn, db: Session = Depends(get_db),
                telegram_user: dict = Depends(require_telegram_user)):
    try:
        application = create_application(
            db, **payload.model_dump(exclude={"term_months"}), telegram_id=int(telegram_user["id"])
        )
    except ValueError as exc:
        raise HTTPException(403, str(exc)) from exc
    if application is None:
        raise HTTPException(404, "Variant not found")
    return {"id": application.id, "status": application.status, "term_months": 12}


def notify_installment_admins(application_id: int, customer: Customer, product: Product | None,
                              variant: ProductVariant | None, telegram_user: dict,
                              image_data: bytes, mime_type: str) -> bool:
    """Send the uploaded passport image and basic applicant identity to each configured admin."""
    admin_ids = settings.admin_ids
    if not settings.bot_token or not admin_ids or not image_data:
        return False
    username = telegram_user.get("username")
    display_name = " ".join(
        part for part in (telegram_user.get("first_name"), telegram_user.get("last_name")) if part
    ) or customer.name or "Без имени"
    identity = f"@{username}" if username else display_name
    caption = (
        "🆕 Новая заявка AVERO на рассрочку\n"
        f"Заявка: #{application_id}\n"
        f"Пользователь: {identity}\n"
        f"Telegram ID: {customer.telegram_id or telegram_user.get('id', '—')}\n"
        f"Модель: {product.brand + ' ' + product.model if product else '—'}\n"
        f"Вариант: {variant.color}, {variant.storage_gb} GB / RAM {variant.ram_gb} GB"
        if variant and product else
        "🆕 Новая заявка AVERO на рассрочку\n"
        f"Заявка: #{application_id}\nПользователь: {identity}\n"
        f"Telegram ID: {customer.telegram_id or telegram_user.get('id', '—')}"
    )
    extension = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(mime_type, "jpg")
    delivered = []
    for admin_id in sorted(admin_ids):
        try:
            response = httpx.post(
                f"https://api.telegram.org/bot{settings.bot_token}/sendPhoto",
                data={"chat_id": str(admin_id), "caption": caption[:1024]},
                files={"photo": (f"AVERO-passport-{application_id}.{extension}", image_data, mime_type)},
                timeout=15,
            )
            response.raise_for_status()
            delivered.append(bool(response.json().get("ok")))
        except (httpx.HTTPError, ValueError):
            delivered.append(False)
    return bool(delivered) and all(delivered)


@app.post("/api/installment-applications/{application_id}/documents/{side}", status_code=201)
async def upload_installment_document(
    application_id: int,
    side: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    telegram_user: dict = Depends(require_telegram_user),
):
    if side != "front":
        raise HTTPException(404, "Only the passport photo side is accepted")
    application = db.get(InstallmentApplication, application_id)
    customer = db.get(Customer, application.customer_id) if application else None
    if customer is None or customer.telegram_id != int(telegram_user["id"]):
        raise HTTPException(404, "Application not found")
    if application.status != "pending":
        raise HTTPException(409, "Documents can only be changed while the application is pending")
    if file.content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise HTTPException(415, "Upload a JPG, PNG or WEBP image")
    data = await file.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(413, "Each passport image must be 5 MB or smaller")
    signatures = {
        "image/jpeg": data[:3] == bytes([0xFF, 0xD8, 0xFF]),
        "image/png": data[:8] == bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]),
        "image/webp": len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP",
    }
    if not signatures.get(file.content_type, False):
        raise HTTPException(415, "The file content does not match its image type")
    nonce = secrets.token_bytes(12)
    aad = f"AVERO:{application_id}:{side}".encode()
    encrypted = passport_cipher().encrypt(nonce, data, aad)
    document = db.scalar(select(InstallmentDocument).where(
        InstallmentDocument.application_id == application_id,
        InstallmentDocument.side == side,
    ))
    if document is None:
        document = InstallmentDocument(application_id=application_id, side=side)
        db.add(document)
    document.mime_type = file.content_type
    document.nonce = nonce
    document.ciphertext = encrypted
    db.commit()
    variant = db.get(ProductVariant, application.variant_id)
    product = db.get(Product, variant.product_id) if variant else None
    notification_sent = notify_installment_admins(
        application.id, customer, product, variant, telegram_user, data, file.content_type
    )
    return {"uploaded": True, "side": side, "admin_notification_sent": notification_sent}


def notify_installment_customer(telegram_id: int | None, status: str, down_payment: Decimal | None) -> bool:
    """Send the decision to the customer; never roll back the admin decision if Telegram is unavailable."""
    if not telegram_id or not settings.bot_token:
        return False
    if status == "approved":
        amount = f"{int(down_payment):,}".replace(",", " ")
        message = (
            "🎉 Ваша заявка AVERO на рассрочку одобрена!\n"
            f"Первоначальный взнос: {amount} сум.\n"
            "Срок рассрочки: 12 месяцев. Свяжитесь с администратором для оформления договора."
        )
    else:
        message = (
            "По вашей заявке AVERO на рассрочку принято решение: отказ.\n"
            "Если у вас есть вопросы, свяжитесь с поддержкой магазина."
        )
    try:
        response = httpx.post(
            f"https://api.telegram.org/bot{settings.bot_token}/sendMessage",
            json={"chat_id": telegram_id, "text": message}, timeout=10,
        )
        response.raise_for_status()
        return bool(response.json().get("ok"))
    except (httpx.HTTPError, ValueError):
        return False


@app.post("/api/admin/installment-applications/{application_id}/decision")
def decision(application_id: int, payload: ApplicationDecision, db: Session = Depends(get_db),
             admin: dict = Depends(require_admin)):
    document_sides = set(db.scalars(select(InstallmentDocument.side).where(
        InstallmentDocument.application_id == application_id
    )).all())
    if document_sides != {"front"}:
        raise HTTPException(409, "The front side of the passport must be uploaded before a decision")
    try:
        application = decide_application(
            db, application_id, payload.status, payload.down_payment_uzs, payload.admin_note
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    if application is None:
        raise HTTPException(404, "Application not found")
    customer = db.get(Customer, application.customer_id)
    notification_sent = notify_installment_customer(
        customer.telegram_id if customer else None,
        application.status,
        application.down_payment_uzs,
    )
    # Retain passport images only until the admin has made a decision.
    for document in db.scalars(select(InstallmentDocument).where(
        InstallmentDocument.application_id == application.id
    )).all():
        db.delete(document)
    db.commit()
    return {"id": application.id, "status": application.status,
            "down_payment_uzs": str(application.down_payment_uzs)
            if application.down_payment_uzs else None,
            "notification_sent": notification_sent}


@app.get("/api/admin/orders")
def admin_orders(db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    rows = db.execute(
        select(Order, Customer, ProductVariant, Product)
        .join(Customer, Order.customer_id == Customer.id)
        .join(ProductVariant, Order.variant_id == ProductVariant.id)
        .join(Product, ProductVariant.product_id == Product.id)
        .where(Order.status != "expired")
        .order_by(Order.id.desc())
        .limit(100)
    ).all()
    return [
        {
            "id": order.id, "customer": customer.name, "phone": customer.phone,
            "address": customer.address, "variant_id": variant.id,
            "amount_uzs": str(order.amount_uzs), "status": order.status,
            "payment_status": order.payment_status, "brand": product.brand,
            "model": product.model, "image_url": product.image_url,
            "color": variant.color, "storage_gb": variant.storage_gb,
            "ram_gb": variant.ram_gb,
        }
        for order, customer, variant, product in rows
    ]


@app.get("/api/admin/installment-applications/{application_id}/documents/{side}")
def download_installment_document(
    application_id: int,
    side: str,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin),
):
    if side != "front":
        raise HTTPException(404, "Only the front passport image is available")
    document = db.scalar(select(InstallmentDocument).where(
        InstallmentDocument.application_id == application_id,
        InstallmentDocument.side == side,
    ))
    if document is None:
        raise HTTPException(404, "Passport image not found")
    aad = f"AVERO:{application_id}:{side}".encode()
    try:
        plain = passport_cipher().decrypt(document.nonce, document.ciphertext, aad)
    except Exception as exc:
        raise HTTPException(500, "Could not decrypt passport image") from exc
    extension = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(document.mime_type, "img")
    return Response(
        content=plain,
        media_type=document.mime_type,
        headers={
            "Content-Disposition": f"attachment; filename=AVERO-passport-{application_id}-{side}.{extension}",
            "Cache-Control": "no-store",
        },
    )


@app.get("/api/admin/installment-applications")
def admin_applications(db: Session = Depends(get_db), admin: dict = Depends(require_admin)):
    rows = db.execute(
        select(InstallmentApplication, Customer, ProductVariant, TelegramUser, Product)
        .join(Customer, InstallmentApplication.customer_id == Customer.id)
        .join(ProductVariant, InstallmentApplication.variant_id == ProductVariant.id)
        .join(Product, ProductVariant.product_id == Product.id)
        .outerjoin(TelegramUser, TelegramUser.telegram_id == Customer.telegram_id)
        .order_by(InstallmentApplication.id.desc())
        .limit(50)
    ).all()
    return [
        {
            "id": application.id,
            "customer": customer.name,
            "phone": customer.phone,
            "username": telegram_user.username if telegram_user else None,
            "telegram_id": customer.telegram_id,
            "product": f"{product.brand} {product.model}",
            "color": variant.color,
            "storage_gb": variant.storage_gb,
            "ram_gb": variant.ram_gb,
            "address": customer.address,
            "variant_id": variant.id,
            "term_months": application.term_months,
            "down_payment_uzs": (
                str(application.down_payment_uzs) if application.down_payment_uzs else None
            ),
            "status": application.status,
            "admin_note": application.admin_note,
            "passport_front_uploaded": db.scalar(select(InstallmentDocument.id).where(
                InstallmentDocument.application_id == application.id, InstallmentDocument.side == "front"
            ).limit(1)) is not None,
            "passport_back_uploaded": db.scalar(select(InstallmentDocument.id).where(
                InstallmentDocument.application_id == application.id, InstallmentDocument.side == "back"
            ).limit(1)) is not None,
        }
        for application, customer, variant, telegram_user, product in rows
    ]


@app.patch("/api/admin/orders/{order_id}/status")
def admin_update_order_status(
    order_id: int,
    payload: dict,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin),
):
    allowed = {"assembling", "courier", "delivered", "cancelled"}
    status = payload.get("status")
    if status not in allowed:
        raise HTTPException(422, "Unsupported order status")
    record = db.get(Order, order_id)
    if record is None:
        raise HTTPException(404, "Order not found")
    if status != "cancelled" and record.payment_status != "paid":
        raise HTTPException(409, "Cannot advance an unpaid order")
    record.status = status
    db.commit()
    return {"id": record.id, "status": record.status}
