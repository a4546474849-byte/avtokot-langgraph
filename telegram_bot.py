import asyncio
import httpx
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

# Конфиг
BOT_TOKEN = "8789171186:AAG7VYat5XofPwtCvAUeud7QhOdIUPG1BCw"
ALLOWED_USERS = {382401183}
ORCHESTRATOR_URL = "http://localhost:8002/orchestrate"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    if message.from_user.id not in ALLOWED_USERS:
        return
    await message.answer("🎯 AVTOKOT Оркестратор готов!\nОтправь задачу — я создам код с review loop.")


@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    if message.from_user.id not in ALLOWED_USERS:
        return
    await message.answer(
        "📋 Команды:\n"
        "/start — начать\n"
        "/help — помощь\n"
        "Просто отправь задачу — например:\n"
        '"Напиши сайт-визитку"\n'
        '"Создай скрипт парсинга"\n'
        '"Сделай калькулятор"'
    )


@dp.message()
async def handle_message(message: types.Message):
    if message.from_user.id not in ALLOWED_USERS:
        return

    # Отправляем в оркестратор
    user_text = message.text
    
    # Показываем что работаем
    status_msg = await message.answer("🔄 Думаю...")

    try:
        async with httpx.AsyncClient(timeout=300) as client:
            resp = await client.post(
                ORCHESTRATOR_URL,
                json={"user_request": user_text, "thread_id": str(message.from_user.id)}
            )
            resp.raise_for_status()
            data = resp.json()

        # Формируем ответ
        result_text = []
        result_text.append(f"✅ Статус: {data['status']}")
        result_text.append(f"📝 Итераций: {data['iterations']}")

        if data.get('saved_paths'):
            result_text.append("\n📁 Файлы:")
            for name, path in data['saved_paths'].items():
                result_text.append(f"  • {name}")

        # Telegram limit 4096 chars
        result_code = data.get('result', '')[:3500]
        result_text.append(f"\n📄 Результат:\n{result_code}")

        await status_msg.edit_text("\n".join(result_text))

    except Exception as e:
        await status_msg.edit_text(f"❌ Ошибка: {str(e)[:200]}")


async def main():
    print("🎯 AVTOKOT Telegram Bot запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
