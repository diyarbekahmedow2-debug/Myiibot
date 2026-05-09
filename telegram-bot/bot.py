import os
import logging
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

CLAUDE_API_URL = "https://api.anthropic.com/v1/messages"
CLAUDE_MODEL = "claude-sonnet-4-20250514"


def ask_claude(history: list[dict]) -> str:
    api_key = os.environ.get("CLAUDE_API_KEY")
    if not api_key:
        raise ValueError("CLAUDE_API_KEY environment variable is not set")

    response = requests.post(
        CLAUDE_API_URL,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": CLAUDE_MODEL,
            "max_tokens": 1024,
            "messages": history,
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["content"][0]["text"]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["history"] = []
    await update.message.reply_text("Привет! Я твой бот")


async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["history"] = []
    await update.message.reply_text("История очищена.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_text = update.message.text
    history = context.user_data.setdefault("history", [])

    history.append({"role": "user", "content": user_text})

    try:
        reply = ask_claude(history)
        history.append({"role": "assistant", "content": reply})
        await update.message.reply_text(reply)
    except requests.HTTPError as e:
        body = e.response.text if e.response is not None else "no response body"
        logger.error("Claude API HTTP error %s: %s", e.response.status_code if e.response is not None else "?", body)
        history.pop()
        await update.message.reply_text("Ошибка при обращении к Claude. Попробуй ещё раз.")
    except Exception as e:
        logger.error("Unexpected error (%s): %s", type(e).__name__, e, exc_info=True)
        history.pop()
        await update.message.reply_text("Что-то пошло не так. Попробуй ещё раз.")


def main() -> None:
    token = os.environ.get("TELEGRAM_TOKEN")
    if not token:
        raise ValueError("TELEGRAM_TOKEN environment variable is not set")

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("clear", clear))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot is starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
