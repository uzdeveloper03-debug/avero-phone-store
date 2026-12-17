import asyncio
import os
import re
from urllib.parse import urlsplit

import httpx
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo, BotCommand, BotCommandScopeChat

from app.documents import build_project_profile_pdf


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
    support_url = os.getenv("SUPPORT_URL", "").strip()
    api_url = (os.getenv("API_BASE_URL", "").strip() or os.getenv("RAILWAY_SERVICE_AVERO_API_URL", "").strip()).rstrip("/")
    internal_api_token = token
    admin_ids = get_admin_ids()
    dp = Dispatcher()

    async def api_request(method: str, path: str, **kwargs):
        if not api_url:
            raise RuntimeError("API_BASE_URL and RAILWAY_SERVICE_AVERO_API_URL are unavailable")
        headers = kwargs.pop("headers", {})
        headers["X-Bot-Api-Token"] = internal_api_token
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
        sell_phone_url = ""
        current_support_url = support_url
        try:
            configured = await api_request("GET", "/api/internal/bot-settings")
            sell_phone_url = str(configured.get("sell_phone_url") or "").strip()
            username = str(configured.get("support_username") or "").strip().lstrip("@")
            if username:
                current_support_url = f"https://t.me/{username}"
        except (httpx.HTTPError, RuntimeError, ValueError) as exc:
            print(f"Bot menu settings unavailable: {type(exc).__name__}")
        buttons = []
        if web_app_url.startswith("https://"):
            buttons.append([InlineKeyboardButton(text="Магазин", web_app=WebAppInfo(url=web_app_url))])
        parsed_sell_url = urlsplit(sell_phone_url)
        valid_sell_url = (
            parsed_sell_url.scheme in {"https", "http"}
            and bool(parsed_sell_url.hostname)
            and "." in parsed_sell_url.hostname
            and not any(ch.isspace() for ch in sell_phone_url)
        )
        if valid_sell_url:
            buttons.append([InlineKeyboardButton(text="Продать телефон", url=sell_phone_url)])
        else:
            if sell_phone_url:
                print("Invalid seller URL in bot settings; using safe fallback button")
            buttons.append([InlineKeyboardButton(text="Продать телефон", callback_data="sell_phone_not_configured")])
        buttons.append([InlineKeyboardButton(text="Документация", callback_data="show_documentation")])
        parsed_support_url = urlsplit(current_support_url)
        valid_support_url = (
            parsed_support_url.scheme == "https"
            and parsed_support_url.netloc == "t.me"
            and bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{4,31}", parsed_support_url.path.strip("/")))
        )
        if valid_support_url:
            buttons.append([InlineKeyboardButton(text="Поддержка", url=current_support_url)])
        else:
            buttons.append([InlineKeyboardButton(text="Поддержка", callback_data="support_not_configured")])
        markup = InlineKeyboardMarkup(inline_keyboard=buttons)
        try:
            if not api_url:
                raise RuntimeError("Banner API URL is not configured")
            async with httpx.AsyncClient(timeout=25) as client:
                response = await client.get(
                    f"{api_url}/api/internal/start-banner",
                    headers={"X-Bot-Api-Token": internal_api_token},
                )
                response.raise_for_status()
            await message.answer_photo(
                photo=BufferedInputFile(response.content, filename="avero-start-banner"),
                reply_markup=markup,
            )
        except (httpx.HTTPError, RuntimeError) as exc:
            print(f"Start banner delivery failed: {type(exc).__name__}")
            await message.answer(
                "Приветственный баннер пока не загружен. Администратор может отправить его с подписью /setbanner.",
                reply_markup=markup,
            )


    @dp.callback_query(F.data == "sell_phone_not_configured")
    async def sell_phone_not_configured(callback: CallbackQuery) -> None:
        await callback.answer("Ссылка для продавцов пока настраивается.", show_alert=True)

    @dp.callback_query(F.data == "support_not_configured")
    async def support_not_configured(callback: CallbackQuery) -> None:
        await callback.answer("Контакт поддержки пока не настроен.", show_alert=True)

    @dp.callback_query(F.data == "show_documentation")
    async def documentation(callback: CallbackQuery) -> None:
        await callback.answer()
        try:
            pdf_settings = await api_request("GET", "/api/internal/bot-settings")
            doc_username = str(pdf_settings.get("support_username") or "").strip().lstrip("@")
            doc_support_url = f"https://t.me/{doc_username}" if doc_username else support_url
            pdf_data = await build_project_profile_pdf(support_url=doc_support_url)
            await callback.bot.send_document(
                chat_id=callback.from_user.id,
                document=BufferedInputFile(pdf_data, filename="AVERO_Information_for_Customers.pdf"),
                caption=(
                    "Информация о магазине AVERO: каталог, оформление покупки и поддержка."
                ),
            )
        except Exception as exc:
            print(f"Documentation PDF generation failed: {type(exc).__name__}")
            await callback.bot.send_message(
                chat_id=callback.from_user.id,
                text="Не удалось подготовить PDF. Попробуйте открыть документацию немного позже.",
            )

    @dp.message(F.photo, F.caption.startswith("/setbanner"))
    async def set_start_banner(message: Message, bot: Bot) -> None:
        if not is_admin(message, admin_ids):
            return
        if not api_url:
            await message.answer("Не настроен адрес API в Railway.")
            return
        photo = message.photo[-1]
        try:
            telegram_file = await bot.get_file(photo.file_id)
            image_stream = await bot.download_file(telegram_file.file_path)
            image_data = image_stream.getvalue() if hasattr(image_stream, "getvalue") else image_stream.read()
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(
                    f"{api_url}/api/internal/start-banner",
                    headers={"X-Bot-Api-Token": internal_api_token},
                    files={"file": ("avero-start-banner.jpg", image_data, "image/jpeg")},
                )
                response.raise_for_status()
                result = response.json()
            await message.answer(
                f"Баннер AVERO сохранён в PostgreSQL ({result['size_bytes']} байт). "
                "Теперь он будет показываться при каждом запуске /start."
            )
        except (httpx.HTTPError, RuntimeError, ValueError) as exc:
            print(f"Start banner upload failed: {type(exc).__name__}")
            await message.answer("Не удалось сохранить баннер. Проверьте доступность API.")

    @dp.message(Command("admin"))
    async def admin(message: Message) -> None:
        if not is_admin(message, admin_ids):
            await message.answer("У вас нет доступа к панели администратора.")
            return
        await message.answer(
            "AVERO — панель администратора\n"
            "/stats — статистика пользователей\n"
            "/orders — последние заказы\n"
            "/applications — заявки на рассрочку\n"
            "/orderstatus ID assembling|courier|delivered|cancelled\n"
            "/decision ID approved СУММА или /decision ID rejected",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="📊 Статистика пользователей", callback_data="admin_show_stats")
            ]]),
        )

    @dp.callback_query(F.data == "admin_show_stats")
    async def statistics_button(callback: CallbackQuery) -> None:
        if callback.from_user.id not in admin_ids:
            await callback.answer("Нет доступа", show_alert=True)
            return
        await callback.answer()
        try:
            data = await api_request("GET", "/api/admin/statistics")
            languages = data.get("languages") or []
            language_lines = [
                f"• {item.get('language') or 'не указан'}: {item.get('count', 0)}"
                for item in languages
            ]
            language_text = "\n".join(language_lines) if language_lines else "• Пока нет данных"
            await callback.message.answer(
                "📊 AVERO — статистика пользователей\n\n"
                f"👥 Всего пользователей: {data.get('total_users', 0)}\n"
                f"🟢 Активны за 24 часа: {data.get('active_24h', 0)}\n"
                f"📅 Активны за 7 дней: {data.get('active_7d', 0)}\n\n"
                f"🆕 Новые сегодня: {data.get('new_today', 0)}\n"
                f"Новые за 7 дней: {data.get('new_7d', 0)}\n"
                f"Новые за 30 дней: {data.get('new_30d', 0)}\n\n"
                f"🌐 Языки Telegram:\n{language_text}"
            )
        except (httpx.HTTPError, RuntimeError, ValueError, KeyError) as exc:
            await callback.message.answer(f"Не удалось загрузить статистику: {type(exc).__name__}")

    @dp.message(Command("stats"))
    async def statistics(message: Message) -> None:
        if not is_admin(message, admin_ids):
            return
        try:
            data = await api_request("GET", "/api/admin/statistics")
            languages = data.get("languages") or []
            language_lines = [
                f"• {item.get('language') or 'не указан'}: {item.get('count', 0)}"
                for item in languages
            ]
            language_text = "\n".join(language_lines) if language_lines else "• Пока нет данных"
            await message.answer(
                "📊 AVERO — статистика пользователей\n\n"
                f"👥 Всего пользователей: {data.get('total_users', 0)}\n"
                f"🟢 Активны за 24 часа: {data.get('active_24h', 0)}\n"
                f"📅 Активны за 7 дней: {data.get('active_7d', 0)}\n\n"
                f"🆕 Новые сегодня: {data.get('new_today', 0)}\n"
                f"Новые за 7 дней: {data.get('new_7d', 0)}\n"
                f"Новые за 30 дней: {data.get('new_30d', 0)}\n\n"
                f"🌐 Языки Telegram:\n{language_text}"
            )
        except (httpx.HTTPError, RuntimeError, ValueError, KeyError) as exc:
            await message.answer(f"Не удалось загрузить статистику: {type(exc).__name__}")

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
        admin_commands = [
            BotCommand(command="admin", description="Панель администратора"),
            BotCommand(command="stats", description="Статистика пользователей"),
            BotCommand(command="orders", description="Последние заказы"),
            BotCommand(command="applications", description="Заявки на рассрочку"),
        ]
        for admin_id in admin_ids:
            try:
                await bot.set_my_commands(admin_commands, scope=BotCommandScopeChat(chat_id=admin_id))
            except Exception as exc:
                print(f"Admin command menu setup failed for {admin_id}: {type(exc).__name__}")
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
