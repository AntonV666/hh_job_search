# 1) Легкий базовый образ с Python 3.11
FROM python:3.11-slim

# 2) Без лишнего шумa
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3) Системные зависимости (aiohttp любит ssl/c-headers)
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential ca-certificates tzdata \
    && rm -rf /var/lib/apt/lists/*

# 4) Рабочая директория
WORKDIR /app

# 5) Сначала зависимости (лучше для кеша)
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# 6) Код
COPY app /app/app

# 7) Непривилегированный пользователь
RUN useradd -m botuser && chown -R botuser:botuser /app
USER botuser

# 8) Логи наружу через volume
VOLUME ["/app/logs"]

# 9) Команда запуска
CMD ["python", "-m", "app.bot"]
