import asyncio,os
from aiogram import Bot,Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton,InlineKeyboardMarkup,WebAppInfo,Message
async def main():
 token=os.getenv("BOT_TOKEN","")
 if not token:raise RuntimeError("BOT_TOKEN is required")
 bot=Bot(token);dp=Dispatcher();web=os.getenv("WEBAPP_URL","https://example.com");support=os.getenv("SUPPORT_URL","https://t.me/")
 @dp.message(CommandStart())
 async def start(message:Message):
  kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Магазин",web_app=WebAppInfo(url=web))],[InlineKeyboardButton(text="Поддержка",url=support)]])
  await message.answer("Bizning magazinga xush kelibsiz! Telefon tanlash uchun pastdagi tugmani bosing!",reply_markup=kb)
 try:await dp.start_polling(bot)
 finally:await bot.session.close()
if __name__=="__main__":asyncio.run(main())
