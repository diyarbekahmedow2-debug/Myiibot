# Telegram Bot

A Python Telegram bot that responds to commands and echoes messages back to users.

## Run & Operate

- Workflow `Telegram Bot` runs the bot automatically via `python3 telegram-bot/bot.py`
- Required secret: `TELEGRAM_TOKEN` — your bot token from @BotFather

## Stack

- Python 3.11
- python-telegram-bot==20.7
- requests==2.31.0

## Where things live

- `telegram-bot/bot.py` — main bot logic
- `telegram-bot/requirements.txt` — Python dependencies

## Product

- `/start` — greets the user with "Привет! Я твой бот"
- `/clear` — clears the user's session data
- Any other text — echoed back to the user

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Gotchas

- Packages are managed via `uv` in `.pythonlibs/`; do not use `pip install` directly
- Use `installLanguagePackages` to add new Python packages
