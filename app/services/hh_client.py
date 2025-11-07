from aiohttp import ClientSession, ClientTimeout
from typing import Sequence, Optional
import asyncio
import logging
import json
import random
import os

def _get_per_page() -> int:
    try:
        val = int(os.getenv("PER_PAGE", "10"))
        # Безопасный диапазон от 1 до 100 (HH max = 100)
        return max(1, min(val, 100))
    except:
        return 10

_HH_URL = "https://api.hh.ru/vacancies"

# Читаем UA из окружения, иначе подставляем “человеческий” дефолт без слова bot
_DEFAULT_UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36"
_USER_AGENT = os.getenv("HH_USER_AGENT", _DEFAULT_UA)
_ACCEPT = "application/json; charset=utf-8"
_ACCEPT_LANG = os.getenv("HH_ACCEPT_LANGUAGE", "ru,en;q=0.8")
_REFERER = os.getenv("HH_REFERER", "https://hh.ru/")

class HHHTTPError(Exception):
    def __init__(self, status: int, body_snippet: str):
        super().__init__(f"HH error {status}: {body_snippet}")
        self.status = status
        self.body_snippet = body_snippet

def build_text_query(keywords: Sequence[str]) -> str:
    return " OR ".join(keywords)

async def _request_with_retries(params: dict, retries: int = 3, base_delay: float = 0.7) -> dict:
    timeout = ClientTimeout(total=15)
    async with ClientSession(
        timeout=timeout,
        headers={
            "User-Agent": _USER_AGENT,
            "Accept": _ACCEPT,
            "Accept-Language": _ACCEPT_LANG,
            "Referer": _REFERER,
        }
    ) as s:
        attempt = 0
        while True:
            attempt += 1
            try:
                async with s.get(_HH_URL, params=params, ssl=True) as resp:
                    text = await resp.text()
                    if resp.status == 200:
                        try:
                            return json.loads(text)
                        except json.JSONDecodeError:
                            raise HHHTTPError(200, "Invalid JSON")

                    snippet = text[:500].replace("\n", " ")

                    # Если это Bad User-Agent — ретраи бессмысленны, сразу ошибка
                    if resp.status == 400 and "bad_user_agent" in snippet:
                        logging.error(f"Bad User-Agent blocked by HH: {_USER_AGENT}")
                        raise HHHTTPError(400, "bad_user_agent")

                    # 429/403/5xx — можно ретраить
                    if resp.status in (429, 403, 500, 502, 503, 504):
                        logging.warning(f"HH status={resp.status}, body={snippet}")
                        if attempt <= retries:
                            delay = base_delay * (2 ** (attempt - 1)) + random.uniform(0, 0.4)
                            await asyncio.sleep(delay)
                            continue

                    raise HHHTTPError(resp.status, snippet)

            except asyncio.TimeoutError:
                if attempt <= retries:
                    delay = base_delay * (2 ** (attempt - 1)) + random.uniform(0, 0.4)
                    logging.warning(f"HH timeout, retry in {delay:.2f}s")
                    await asyncio.sleep(delay)
                    continue
                raise HHHTTPError(599, "Timeout")


async def fetch_vacancies(keywords: Sequence[str], area_id: Optional[str], per_page: Optional[int] = None) -> list[dict]:
    if per_page is None:
        per_page = _get_per_page()

    params = {
        "text": build_text_query(keywords),
        "per_page": per_page,
        "page": 0,
    }
    if area_id:
        params["area"] = area_id

    data = await _request_with_retries(params=params, retries=3)
    return data.get("items", [])


def format_vacancies(items: list[dict]) -> str:
    if not items:
        return "Ничего не нашлось. Попробуйте другие ключевые слова или другой город."
    lines = []
    for i, v in enumerate(items, 1):
        name = v.get("name") or "Без названия"
        employer = (v.get("employer") or {}).get("name") or "—"
        alt = v.get("alternate_url") or v.get("url") or ""
        salary = v.get("salary") or {}
        sal_text = "зарплата не указана"
        if salary:
            frm = salary.get("from")
            to = salary.get("to")
            cur = salary.get("currency") or ""
            if frm and to:
                sal_text = f"{frm}–{to} {cur}"
            elif frm:
                sal_text = f"от {frm} {cur}"
            elif to:
                sal_text = f"до {to} {cur}"
        lines.append(f"{i}) {name} ({employer}) — {sal_text}\n{alt}")
    return "\n\n".join(lines)

