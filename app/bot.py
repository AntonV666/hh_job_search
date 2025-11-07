import asyncio
import logging
import os
from dotenv import load_dotenv

# ЗАГРУЖАЕМ .env ДО импортов хэндлеров
load_dotenv()

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand, BotCommandScopeDefault

from .handlers import start, flow, rejects, admin

def setup_logging():
    log_file = os.getenv("BOT_LOGFILE", "bot.log")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )

async def set_commands(bot: Bot):
    commands = [
        BotCommand(command="start", description="Начать"),
        BotCommand(command="export_logs", description="Экспорт логов (админ)"),
    ]
    await bot.set_my_commands(commands, scope=BotCommandScopeDefault())

async def main():
    setup_logging()
    # load_dotenv()

    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN not set")

    bot = Bot(token=token)
    dp = Dispatcher()

    # Роутеры
    dp.include_router(start.router)
    dp.include_router(flow.router)
    dp.include_router(admin.router)
    dp.include_router(rejects.router)

    await set_commands(bot)

    # Строгий список апдейтов (без лишнего)
    await dp.start_polling(
        bot,
        allowed_updates=["message"]
    )

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
