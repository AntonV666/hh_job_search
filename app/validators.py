import re

def normalize_keywords(text: str) -> list[str] | None:
    # Разделяем по запятым/точкам с запятой/слешам/пробелам
    raw = re.split(r"[,\n;/]+", text.strip())
    words = [w.strip() for w in raw if w.strip()]
    if not words:
        return None
    # Фильтр мусора и длины
    words = [w for w in words if 2 <= len(w) <= 40]
    return words[:10] if words else None

def normalize_city(text: str) -> str | None:
    t = text.strip()
    if len(t) < 2 or len(t) > 50:
        return None
    # Запрещаем спецсимволы, оставим буквы/цифры/пробел/дефис
    if not re.fullmatch(r"[A-Za-zА-Яа-яЁё \-]+", t):
        return None
    return t
