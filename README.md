# HH Jobs Bot

Асинхронный Telegram-бот на aiogram v3. Ищет вакансии на hh.ru по ключевым словам и городу. Возвращает до 20 результатов.

## Запуск

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# заполнить BOT_TOKEN и ADMIN_ID
python -m app.bot
