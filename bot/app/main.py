import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo


def get_admin_ids() -> set[int]:
    raw_ids = os.getenv("ADMIN_TELEGRAM_IDS", "")
    return {int(value.strip()) for value in raw_ids.split(",") if value.strip().isdigit()}


async def main() -> None:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN is required")

    web_app_url = os.getenv("WEBAPP_URL", "").strip()
    support_url = os.getenv("SUPPORT_URL", "https://t.me/").strip()
    admin_ids = get_admin_ids()

    bot = Bot(token)
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start(message: Message) -> None:
        buttons = []
        if web_app_url.startswith("https://"):
            buttons.append(
                [InlineKeyboardButton(text="Магазин", web_app=WebAppInfo(url=web_app_url))]
            )
        buttons.append([InlineKeyboardButton(text="Поддержка", url=support_url)])
        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
        await message.answer(
            "Bizning magazinga xush kelibsiz! Telefon tanlash uchun pastdagi tugmani bosing!",
            reply_markup=keyboard,
        )

    @dp.message(Command("admin"))
    async def admin(message: Message) -> None:
        if message.from_user is None or message.from_user.id not in admin_ids:
            await message.answer("У вас нет доступа к панели администратора.")
            return
        await message.answer(
            "AVERO — панель администратора\n\n"
            "Доступ подтверждён. Telegram ID добавлен в список администраторов.\n"
            "Управление товарами, заказами, заявками на рассрочку и платежами "
            "будет подключаться к защищённому API по мере готовности соответствующих модулей."
        )

    @dp.message(Command("myid"))
    async def my_id(message: Message) -> None:
        if message.from_user is not None:
            await message.answer(f"Ваш Telegram ID: {message.from_user.id}")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
