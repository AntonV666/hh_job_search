from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from ..states import SearchStates
from ..validators import normalize_keywords, normalize_city
from ..services.hh_client import fetch_vacancies, format_vacancies
from ..services.areas_cache import areas_cache
from ..services.logger import append_csv
import os

router = Router(name="flow")

LOG_DIR = os.getenv("LOG_DIR", "logs")
LOG_FILE = os.getenv("LOG_FILE", "search_log.csv")

@router.message(SearchStates.waiting_keywords, F.text)
async def get_keywords(message: types.Message, state: FSMContext):
    words = normalize_keywords(message.text)
    if not words:
        return await message.answer("Введите ключевые слова через запятую. Пример: Python, Django")
    await state.update_data(keywords=words)
    await message.answer("Отлично! Теперь введите город поиска (например: Уфа, Москва, Екатеринбург).")
    await state.set_state(SearchStates.waiting_city)

@router.message(SearchStates.waiting_keywords)
async def reject_non_text_on_keywords(message: types.Message):
    await message.answer("Введите текст с ключевыми словами, пожалуйста.")

@router.message(SearchStates.waiting_city, F.text)
async def get_city_and_search(message: types.Message, state: FSMContext):
    city = normalize_city(message.text)
    if not city:
        return await message.answer("Город должен быть текстом без спецсимволов. Пример: Новосибирск")

    data = await state.get_data()
    keywords = data.get("keywords", [])
    try:
        area_id = await areas_cache.find_city_id(city)
        if not area_id:
            await message.answer("Не нашёл такой город в базе HH. Попробуйте ввести другой (например: Уфа).")
            return

        items = await fetch_vacancies(keywords, area_id)
        text = format_vacancies(items)
        await message.answer(text)

        # логирование
        append_csv(LOG_DIR, LOG_FILE, message.from_user.id, keywords, city)

    except HHHTTPError as e:
        logging.exception("HHHTTPError during fetch")
        if e.status == 400 and "bad_user_agent" in e.body_snippet.lower():
            await message.answer(
                "HH отклонил запрос из-за некорректного User-Agent. "
                "Сообщи администратору, чтобы он обновил строку HH_USER_AGENT в .env на нормальный идентификатор."
            )
        # Дружелюбные сообщения для частых статусов:
        if e.status == 403:
            await message.answer("HH отклонил запрос (403). Чаще бывает из-за заголовка User-Agent или ограничений по доступу. Попробуйте позже или другие параметры.")
        elif e.status == 429:
            await message.answer("Слишком много запросов к HH (429). Подождите минутку и попробуйте снова.")
        elif e.status in (500, 502, 503, 504, 599):
            await message.answer("Проблемы на стороне HH или сеть нестабильна. Попробуйте ещё раз чуть позже.")
        else:
            await message.answer("Произошла ошибка при запросе к HH. Попробуйте позже или измените запрос.")
    except Exception:
        logging.exception("Unexpected error during fetch")
        await message.answer("Непредвиденная ошибка. Попробуйте позже.")
    finally:
        await state.clear()

@router.message(SearchStates.waiting_city)
async def reject_non_text_on_city(message: types.Message):
    await message.answer("Введите название города текстом, пожалуйста.")
