# AVERO Phone Store

Telegram-first smartphone shop for Uzbekistan. Stack: FastAPI, PostgreSQL, aiogram 3, React, TypeScript and Vite.

## Development
Backend: `cd backend && python -m venv .venv && . .venv/bin/activate && pip install -e '.[dev]'`; configure `.env` from `.env.example`, run `alembic upgrade head` and `uvicorn app.main:app --reload`.
Mini App: `cd miniapp && npm install && npm run dev`. Bot: `cd bot && pip install -e . && python -m app.main`.
Checks: backend `pytest` and `ruff check app tests`; frontend `npm run build`.

This is a development foundation, not production-ready. Production requires verified Telegram admin authentication, real provider integration, secure private document storage, legal review, deployment configuration and end-to-end tests. Never commit secrets/documents or collect CVV; use hosted checkout.
