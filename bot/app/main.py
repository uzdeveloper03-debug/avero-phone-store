import asyncio
import os

import httpx
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo


def get_admin_ids() -> set[int]:
    return {
        int(value.strip())
        for value in os.getenv("ADMIN_TELEGRAM_IDS", "").split(",")
        if value.strip().isdigit()
    }


def is_admin(message: Message, admin_ids: set[int]) -> bool:
    return message.from_user is not None and message.from_user.id in admin_ids


async def main() -> None:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN is required")

    web_app_url = os.getenv("WEBAPP_URL", "").strip()
    support_url = os.getenv("SUPPORT_URL", "https://t.me/").strip()
    api_url = os.getenv("API_BASE_URL", "").rstrip("/")
    admin_api_token = os.getenv("ADMIN_API_TOKEN", "").strip()
    admin_ids = get_admin_ids()
    dp = Dispatcher()

    async def api_request(method: str, path: str, **kwargs):
        if not api_url or not admin_api_token:
            raise RuntimeError("API_BASE_URL and ADMIN_API_TOKEN must be configured")
        headers = kwargs.pop("headers", {})
        headers["X-Admin-Api-Token"] = admin_api_token
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.request(method, f"{api_url}{path}", headers=headers, **kwargs)
            response.raise_for_status()
            return response.json()

    @dp.message(CommandStart())
    async def start(message: Message) -> None:
        if message.from_user is not None:
            try:
                await api_request(
                    "POST", "/api/internal/telegram-users",
                    json={
                        "id": message.from_user.id,
                        "username": message.from_user.username,
                        "first_name": message.from_user.first_name,
                        "last_name": message.from_user.last_name,
                        "language_code": message.from_user.language_code,
                    },
                )
            except (httpx.HTTPError, RuntimeError, ValueError) as exc:
                print(f"Telegram user registration failed: {type(exc).__name__}")
        buttons = []
        if web_app_url.startswith("https://"):
            buttons.append(
                [InlineKeyboardButton(text="Магазин", web_app=WebAppInfo(url=web_app_url))]
            )
        buttons.append([InlineKeyboardButton(text="Поддержка", url=support_url)])
        await message.answer(
            "Bizning magazinga xush kelibsiz! Telefon tanlash uchun pastdagi tugmani bosing!",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
        )

    @dp.message(Command("admin"))
    async def admin(message: Message) -> None:
        if not is_admin(message, admin_ids):
            await message.answer("У вас нет доступа к панели администратора.")
            return
        await message.answer(
            "AVERO — панель администратора\n"
            "/orders — последние заказы\n"
            "/applications — заявки на рассрочку\n"
            "/orderstatus ID assembling|courier|delivered|cancelled\n"
            "/decision ID approved СУММА или /decision ID rejected"
        )

    @dp.message(Command("orders"))
    async def orders(message: Message) -> None:
        if not is_admin(message, admin_ids):
            return
        try:
            records = await api_request("GET", "/api/admin/orders")
            if not records:
                await message.answer("Заказов пока нет.")
                return
            lines = [
                f"#{x['id']} · {x['customer']} · {x['phone']}\n"
                f"{x['amount_uzs']} UZS · оплата: {x['payment_status']} · статус: {x['status']}"
                for x in records
            ]
            await message.answer("\n\n".join(lines)[:4000])
        except (httpx.HTTPError, RuntimeError, ValueError) as exc:
            await message.answer(f"Не удалось загрузить заказы: {type(exc).__name__}")

    @dp.message(Command("applications"))
    async def applications(message: Message) -> None:
        if not is_admin(message, admin_ids):
            return
        try:
            records = await api_request("GET", "/api/admin/installment-applications")
            if not records:
                await message.answer("Заявок на рассрочку пока нет.")
                return
            lines = [
                f"#{x['id']} · {x['customer']} · {x['phone']}\n"
                f"Вариант #{x['variant_id']} · 12 мес. · статус: {x['status']}"
                for x in records
            ]
            await message.answer("\n\n".join(lines)[:4000])
        except (httpx.HTTPError, RuntimeError, ValueError) as exc:
            await message.answer(f"Не удалось загрузить заявки: {type(exc).__name__}")

    @dp.message(Command("orderstatus"))
    async def order_status(message: Message) -> None:
        if not is_admin(message, admin_ids):
            return
        parts = (message.text or "").split()
        if len(parts) != 3:
            await message.answer("Формат: /orderstatus ID assembling|courier|delivered|cancelled")
            return
        try:
            result = await api_request(
                "PATCH", f"/api/admin/orders/{int(parts[1])}/status",
                json={"status": parts[2]},
            )
            await message.answer(f"Заказ #{result['id']}: {result['status']}")
        except (httpx.HTTPError, RuntimeError, ValueError) as exc:
            await message.answer(f"Не удалось изменить статус: {type(exc).__name__}")

    @dp.message(Command("decision"))
    async def decision(message: Message) -> None:
        if not is_admin(message, admin_ids):
            return
        parts = (message.text or "").split(maxsplit=3)
        if len(parts) < 3 or parts[2] not in {"approved", "rejected"}:
            await message.answer("Формат: /decision ID approved СУММА или /decision ID rejected")
            return
        try:
            amount = int(parts[3]) if len(parts) == 4 and parts[2] == "approved" else None
            result = await api_request(
                "POST", f"/api/admin/installment-applications/{int(parts[1])}/decision",
                json={
                    "status": parts[2],
                    "down_payment_uzs": amount,
                    "admin_note": "",
                },
            )
            await message.answer(
                f"Заявка #{result['id']}: {result['status']}; "
                f"первоначальный взнос: {result['down_payment_uzs'] or '—'}"
            )
        except (httpx.HTTPError, RuntimeError, ValueError) as exc:
            await message.answer(f"Не удалось обработать заявку: {type(exc).__name__}")

    @dp.message(Command("myid"))
    async def my_id(message: Message) -> None:
        if message.from_user is not None:
            await message.answer(f"Ваш Telegram ID: {message.from_user.id}")

    bot = Bot(token)
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
