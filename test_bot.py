import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from telegram import Update
from telegram.error import Forbidden, RetryAfter

import bot

TOKEN = "123456:TEST"


def make_update(chat_id=-100, name="Ana", title="Balcony Garden"):
    return Update.de_json(
        {
            "update_id": 1,
            "chat_join_request": {
                "chat": {"id": chat_id, "type": "channel", "title": title},
                "from": {"id": 7, "is_bot": False, "first_name": name},
                "user_chat_id": 70,
                "date": 1760000000,
            },
        },
        None,
    )


def run(update, side_effect=None, **settings):
    values = {"token": TOKEN, "welcome_text": "Hi {name}, welcome to {chat}"} | settings
    sender = SimpleNamespace(send_message=AsyncMock(side_effect=side_effect))
    context = SimpleNamespace(
        bot=sender, bot_data={"settings": bot.Settings(**values)}
    )
    asyncio.run(bot.greet(update, context))
    return sender.send_message


def test_writes_to_the_join_request_chat():
    call = run(make_update()).await_args.kwargs
    assert call["chat_id"] == 70
    assert call["text"] == "Hi Ana, welcome to Balcony Garden"
    assert call["reply_markup"] is None


def test_button():
    call = run(make_update(), button_text="Rules", button_url="https://example.com")
    button = call.await_args.kwargs["reply_markup"].inline_keyboard[0][0]
    assert (button.text, button.url) == ("Rules", "https://example.com")


def test_ignores_other_chats():
    run(make_update(chat_id=-200), chat_ids=frozenset({-100})).assert_not_awaited()


def test_blocked_user_does_not_crash():
    assert run(make_update(), side_effect=Forbidden("blocked")).await_count == 1


def test_retries_once_after_flood_wait():
    assert run(make_update(), side_effect=[RetryAfter(0), None]).await_count == 2


def test_names_with_braces_are_safe():
    assert bot.build_message("Hi {name} in {chat} {x}", "{chat}", "A") == "Hi {chat} in A {x}"


def test_settings(tmp_path):
    text = tmp_path / "w.txt"
    text.write_text("Hello")
    env = {"BOT_TOKEN": TOKEN, "WELCOME_FILE": str(text), "CHAT_IDS": "-1, -2"}
    assert bot.load_settings(env).chat_ids == {-1, -2}
    with pytest.raises(SystemExit):
        bot.load_settings({})
    with pytest.raises(SystemExit):
        bot.load_settings(env | {"BUTTON_TEXT": "Only text"})


def test_application_handles_join_requests():
    app = bot.build_application(bot.Settings(TOKEN, "Hi"))
    assert any(handler.check_update(make_update()) for handler in app.handlers[0])
