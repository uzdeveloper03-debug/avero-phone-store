# AVERO Phone Store

Telegram-first smartphone shop for Uzbekistan. Stack: FastAPI, PostgreSQL, aiogram 3, React, TypeScript and Vite.

## Local development

- Backend: `cd backend && python -m venv .venv && . .venv/bin/activate && pip install -e '.[dev]'`
- Copy `backend/.env.example` to `backend/.env`, set local values, run `cd backend && alembic upgrade head && uvicorn app.main:app --reload`.
- Mini App: `cd miniapp && npm install && npm run dev`.
- Bot: `pip install -r bot/requirements.txt`, set bot environment variables, then `python -m bot.app.main`.
- CI checks backend migrations/lint/tests, bot dependency install/syntax and Mini App production build.

## Render deployment

A starter Blueprint is provided in `render.yaml`. Create a Blueprint in Render and select this repository. The Blueprint provisions PostgreSQL, the API, Mini App static site and a continuously running Telegram bot worker.

Before deploying, provide:
- `BOT_TOKEN`: token created with Telegram BotFather; use the same token for API and bot.
- `TOLOVGO_API_KEY`: merchant API key.
- `TOLOVGO_WEBHOOK_SECRET`: webhook signing secret, only after confirming the exact signature protocol with TolovGo.
- `SUPPORT_URL`: real AVERO support username URL.

The admin Telegram ID is configured as `8439040735`. The Blueprint generates `SECRET_KEY` and an internal `ADMIN_API_TOKEN`; the bot receives the latter through a private Render service reference. Do not paste tokens into source files or commit them.

**Cost notice:** Render background workers require a paid instance. The Blueprint uses the Starter worker so Telegram polling stays online; creating it may incur a recurring charge. Review Render's displayed price and approve it before creating the Blueprint. The free PostgreSQL plan may have a limited lifetime; do not use it for durable production customer/order records without checking the current plan terms and arranging backups.

## Current implementation boundary

Implemented: product catalogue API, one-time order creation, TolovGo checkout initiation scaffold, installment application submission/decision, protected admin API routes, Telegram admin commands for viewing orders/applications and changing order/application status, RU/UZ Mini App scaffold, database migration and CI.

Not yet production-verified: TolovGo's actual create/status response and webhook signature contract; successful live/test payment round-trip; installment contract, down-payment collection, repayment ledger and schedule; private encrypted document upload/retention; customer order history; delivery and payment notification worker; legal review for Uzbekistan. Do not accept real customer payments or identity documents until these are implemented and independently tested.

No card number, expiry or CVV should be collected or stored. Use the provider-hosted checkout. Keep identity documents private, encrypted, access-controlled and subject to a documented retention/deletion policy.
