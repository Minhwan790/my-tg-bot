import asyncio
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

TOKEN = "9289054137:AAFgpa7DtsXa24bz2FxAjrp7WmBAQkjDwNA"
ADMIN_ID = 8871585400

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def cmd_start(message: Message):
    text = (
        "Здравствуйте!\n\n"
        "Отправьте своё сообщение и мы ответим в ближайшее время.\n"
        "Это полностью анонимно \n\n"
        "Создано с помощью @AnonCreatorBot"
    )
    await message.answer(text)

@dp.message(F.chat.id == ADMIN_ID, F.reply_to_message)
async def reply_to_user(message: Message):
    original_text = message.reply_to_message.text or message.reply_to_message.caption or ""
    if "ID: " in original_text:
        try:
            user_id = int(original_text.split("ID: ")[1].split("\n")[0])
            await message.copy_to(chat_id=user_id)
            await message.answer("✅ Ответ отправлен")
        except Exception as e:
            await message.answer(f"Не удалось отправить: {e}")

@dp.message(F.chat.id != ADMIN_ID)
async def forward_from_user(message: Message):
    user = message.from_user
    username = f"@{user.username}" if user.username else "без ника"
    header = f"📩 От: {user.full_name} ({username})\nID: {user.id}\n" + "—" * 15
    try:
        await bot.send_message(chat_id=ADMIN_ID, text=header)
        await message.copy_to(chat_id=ADMIN_ID)
        await message.answer("Сообщение отправлено!")
    except Exception as e:
        print(f"Ошибка: {e}")

async def handle(request):
    return web.Response(text="Bot is alive!")

async def main():
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
