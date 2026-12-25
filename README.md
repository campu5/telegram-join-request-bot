# Telegram Join Request Bot

A free, open source **Telegram welcome bot for join requests**, written in Python. When someone asks to join your channel or group, it sends them a welcome message in a private chat while their request is waiting, even if they never started the bot.

It is not an auto-approve bot. It never approves or declines anyone, so you keep that decision.

![Example of the welcome message the bot sends after a join request, with a Read the rules button](docs/example-message.png)

- About 130 lines, one dependency ([python-telegram-bot](https://python-telegram-bot.org))
- Your own text with the person's name and the channel name
- One optional link button
- Works in several channels and groups with one bot

## Set it up

You need Python 3.10 or newer.

**1. Make the bot.** Open [@BotFather](https://t.me/BotFather), send `/newbot` and copy the token.

**2. Add it to your channel.** Make the bot an admin and turn on **Invite Users via Link**. It needs no other right.

**3. Create an invite link that asks for approval.** In the channel settings open Invite Links, create a link and turn on admin approval. People who join through a normal link don't send a request, so the bot can't greet them.

**4. Run it.**

```bash
git clone https://github.com/campu5/telegram-join-request-bot.git
cd telegram-join-request-bot
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp env.example .env        # put your token in .env
set -a && source .env && set +a
python bot.py
```

**5. Test it.** Open the link from a second Telegram account and ask to join. The message should arrive within seconds.

## Change the message

Edit `welcome.txt`. `{name}` becomes the person's first name and `{chat}` the name of the channel.

| Setting in `.env` | What it does |
|---|---|
| `BOT_TOKEN` | The token from @BotFather. Required |
| `BUTTON_TEXT`, `BUTTON_URL` | One button under the message. Set both or neither. Put quotes around text with spaces |
| `CHAT_IDS` | Only react in these chats. Empty means every chat where the bot is an admin |

Restart the bot after a change.

## How it works

When someone asks to join, Telegram sends the bot a [`chat_join_request`](https://core.telegram.org/bots/api#chatjoinrequest) update. It contains `user_chat_id`, a private chat the bot may write to for up to five minutes, as long as nobody has handled the request. That is why the bot answers right away.

## It doesn't send anything

| What you see | Likely reason |
|---|---|
| Nothing in the log | The bot isn't an admin, or **Invite Users via Link** is off |
| Nothing in the log, rights are fine | The link doesn't ask for approval, so there is no request |
| `Not delivered` | The request was approved or declined first, or the person blocked the bot |
| `Conflict` error | The same token is running somewhere else. Use a separate bot for each program |

There is a longer list in [Why your bot isn't messaging people who ask to join](https://getjoinpilot.com/blogs/guides/telegram-join-request-bot-not-sending-messages).

## Do I need a bot for this?

Not always. Since August 2026 Telegram has its own [welcome messages](https://telegram.org/blog/welcome-messages-buttons-TG-13) for groups and channels. People see those after they join. Use a bot when you want to reach them earlier, while they wait for approval.

If you want everyone let in automatically, you need an auto-approve bot instead. [Telegram Join Request Bots Compared](https://getjoinpilot.com/blogs/guides/telegram-join-request-bots-compared) puts several of them side by side, with prices.

## Keep your token safe

Anyone with the token controls your bot. Keep it in `.env`, which Git ignores here. If it leaks, send `/revoke` to @BotFather.

Only write what people expect when they ask to join. Messages that look like spam get bots reported and limited.

## Tests

```bash
pip install pytest
pytest
```

## This bot or RequestFlow?

We also build [RequestFlow](https://getjoinpilot.com/pages/requestflow), a paid hosted service for the same job. This bot is a separate, free example and doesn't need it.

| | This bot | RequestFlow |
|---|---|---|
| Price | Free | From $33 for 30 days, paid in USDT |
| Where it runs | On your own computer or server | Hosted, nothing to install |
| Messages | One text for all your channels | Its own text and buttons for each channel, up to 5 channels |
| Follow-up message | No | Yes |
| Delivery status | In the log | In a dashboard |
| Approves people | Never | Never |

This bot is enough if you can keep a Python script running and one message will do.

Found a mistake? Open an issue.

## License

[MIT](LICENSE)
