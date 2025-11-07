from aiogram import Router, types
from aiogram.filters import Command
from ..keyboards import start_kb
from ..states import SearchStates
from ..rate_limit import rate_limiter

router = Router(name="start")

@router.message(Command("start"))
async def cmd_start(message: types.Message, state):
    if not rate_limiter.allow(message.from_user.id):
        return await message.answer("Слишком часто. Подождите немного.")
    await state.clear()
    await message.answer(
        "👋 Привет! Я помогу найти вакансии на hh.ru.\n\nСначала введите ключевые слова (через запятую), например: Python, Django",
        reply_markup=start_kb
    )
    await state.set_state(SearchStates.waiting_keywords)

@router.message(lambda m: (m.text or "").strip().lower() == "старт")
async def btn_start(message: types.Message, state):
    # то же, что и /start
    return await cmd_start(message, state)
