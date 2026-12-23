# Tanishuv

Telegram dating Mini App for adults 18+ (Uzbek/Russian), FastAPI + aiogram + PostgreSQL.

## Railway
Connect this repository to service `tanishuv-app`. Set variables:
- `BOT_TOKEN`: token from @BotFather (secret; never commit it).
- `DATABASE_URL`: `${{Postgres.DATABASE_URL}}`
- `WEBAPP_URL`: the public HTTPS domain generated for `tanishuv-app`.
- `ADMIN_TELEGRAM_IDS`: optional comma-separated numeric Telegram IDs.
- `SECRET_KEY`: optional long random value.

Generate a public domain for `tanishuv-app`, set WEBAPP_URL to it, then deploy. The bot uses long polling; no webhook is required. Health check: /health.

## Local
Install requirements and run `uvicorn app.main:app --reload`. Copy `.env.example` to `.env`. Without BOT_TOKEN, web/API starts but the bot polling worker stays disabled.

## MVP features
18+ server-side validation, Telegram WebApp HMAC authentication, profiles, discovery, likes/mutual matches, text chat, block/report, pause/delete profile. No phone numbers or precise GPS are exposed. Photos are HTTPS URLs (max 5); file uploads and image chat are not implemented. Reports require human admin review. Users should meet in public and never send money to strangers.
