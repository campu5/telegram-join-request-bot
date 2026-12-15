"""Telegram join request bot: greets people who ask to join your channel or group.

It never approves or declines anyone. That stays with the admins.
"""

import asyncio
import logging
import os
from dataclasses import dataclass
from pathlib import Path

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.error import RetryAfter, TelegramError
from telegram.ext import (
    Application,
    ChatJoinRequestHandler,
    CommandHandler,
    ContextTypes,
    filters,
)

log = logging.getLogger("join-request-bot")

MAX_MESSAGE_LENGTH = 4096


@dataclass(frozen=True)
class Settings:
    token: str
    welcome_text: str
    button_text: str = ""
    button_url: str = ""
    chat_ids: frozenset[int] = frozenset()


def load_settings(env=os.environ) -> Settings:
    token = env.get("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("BOT_TOKEN is missing. Get one from @BotFather.")

    path = Path(env.get("WELCOME_FILE") or Path(__file__).with_name("welcome.txt"))
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        raise SystemExit(f"{path} is empty. Write your welcome message there.")

    button_text = env.get("BUTTON_TEXT", "").strip()
    button_url = env.get("BUTTON_URL", "").strip()
    if bool(button_text) != bool(button_url):
        raise SystemExit("Set both BUTTON_TEXT and BUTTON_URL, or neither.")

    raw_ids = env.get("CHAT_IDS", "").replace(",", " ").split()
    try:
        chat_ids = frozenset(int(value) for value in raw_ids)
    except ValueError:
        raise SystemExit("CHAT_IDS must be numbers, for example -1001234567890.")

    return Settings(token, text, button_text, button_url, chat_ids)


def build_message(template: str, name: str, chat: str) -> str:
    """Fill in {name} and {chat}. Other braces in the text are left alone."""
    # One pass, so a user whose name is "{chat}" can't change the message.
    parts = template.split("{name}")
    filled = name.join(part.replace("{chat}", chat) for part in parts)
    return filled[:MAX_MESSAGE_LENGTH]


async def greet(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    request = update.chat_join_request
    settings: Settings = context.bot_data["settings"]

    if settings.chat_ids and request.chat.id not in settings.chat_ids:
        return

    text = build_message(
        settings.welcome_text, request.from_user.first_name, request.chat.title or ""
    )
    keyboard = None
    if settings.button_url:
        keyboard = InlineKeyboardMarkup(
            [[InlineKeyboardButton(settings.button_text, url=settings.button_url)]]
        )

    async def send() -> None:
        # user_chat_id, not from_user.id: Telegram opens this chat for up to
        # five minutes, even if the person never started the bot.
        await context.bot.send_message(
            chat_id=request.user_chat_id, text=text, reply_markup=keyboard
        )

    try:
        try:
            await send()
        except RetryAfter as error:
            wait = error.retry_after
            seconds = wait.total_seconds() if hasattr(wait, "total_seconds") else wait
            await asyncio.sleep(seconds)
            await send()
    except TelegramError as error:
        log.warning("Not delivered in chat %s: %s", request.chat.id, error)
    else:
        log.info("Welcome message delivered in chat %s", request.chat.id)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "Hi! I send a welcome message to people who ask to join a channel."
    )


def build_application(settings: Settings) -> Application:
    app = Application.builder().token(settings.token).concurrent_updates(True).build()
    app.bot_data["settings"] = settings
    app.add_handler(ChatJoinRequestHandler(greet))
    app.add_handler(CommandHandler("start", start, filters=filters.ChatType.PRIVATE))
    return app


def main() -> None:
    logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)
    # httpx logs full request URLs, and those contain the bot token.
    logging.getLogger("httpx").setLevel(logging.WARNING)

    app = build_application(load_settings())
    app.run_polling(allowed_updates=["chat_join_request", "message"])


if __name__ == "__main__":
    main()
