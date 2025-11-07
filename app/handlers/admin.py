import os
import logging
from aiogram import Router, types
from aiogram.filters import Command
from ..services.logger import export_excel

router = Router(name="admin")

ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
LOG_DIR = os.getenv("LOG_DIR", "logs")
CSV_NAME = os.getenv("LOG_FILE", "search_log.csv")
LOG_PATH_ENV = os.getenv("BOT_LOGFILE", "bot.log")

@router.message(Command("export_logs"))
async def export_logs(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return await message.answer("Команда доступна только администратору.")
    path = export_excel(LOG_DIR, CSV_NAME)
    if not path:
        return await message.answer("Логов пока нет.")
    await message.answer_document(types.FSInputFile(path), caption="Логи выгружены.")


@router.message(Command("last_error"))
async def last_error(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return await message.answer("Команда доступна только администратору.")
    try:
        if not os.path.exists(LOG_PATH_ENV):
            return await message.answer("Файл логов не найден.")
        # вернём последние ~3 строки
        with open(LOG_PATH_ENV, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()[-3:]
        txt = "".join(lines).strip() or "Лог пуст."
        # чтобы не переполнять, урезаем до 2000 символов
        if len(txt) > 2000:
            txt = txt[-2000:]
        await message.answer(f"Последние логи:\n\n{txt}")
    except Exception as e:
        logging.exception("last_error failed")
        await message.answer("Не удалось прочитать лог.")
