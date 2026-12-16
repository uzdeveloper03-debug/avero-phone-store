# Railway deployment for AVERO

Deploy the three directories as three separate Railway services from branch `feature/initial-project`.

## 1. PostgreSQL
Add a Railway PostgreSQL database to the project. In the API service, set `DATABASE_URL` to the PostgreSQL service reference `${{Postgres.DATABASE_URL}}` (select the actual database service name in Railway's variable picker).

## 2. API service
Create a GitHub service from this repository and set its Root Directory to `/backend`. Railway will use `backend/railway.json`.
Set variables:
- `APP_ENV=production`
- `DATABASE_URL=${{Postgres.DATABASE_URL}}`
- `SECRET_KEY` to a long random secret
- `BOT_TOKEN` to the BotFather token
- `ADMIN_TELEGRAM_IDS=8439040735`
- `ADMIN_API_TOKEN` to a separate long random secret
- `CORS_ORIGINS` to the public Mini App URL (once generated)
- `TOLOVGO_API_KEY` and `TOLOVGO_WEBHOOK_SECRET` only after verifying the merchant callback contract.

The service runs Alembic migrations before starting FastAPI and checks `/health`.

## 3. Bot service
Create another GitHub service from the same repository, same branch, with Root Directory `/bot`. Railway will use `bot/railway.json`.
Set:
- `BOT_TOKEN` (same bot token as API)
- `ADMIN_TELEGRAM_IDS=8439040735`
- `ADMIN_API_TOKEN` (exactly the same value as API service)
- `API_BASE_URL` (public API service URL)
- `WEBAPP_URL` (public Mini App URL)
- `SUPPORT_URL` (real support Telegram URL)

This is a continuously running polling worker. Keep only one active polling instance for this bot token.

## 4. Mini App service
Create a third GitHub service from the same repository and branch, Root Directory `/miniapp`. Railway will use `miniapp/railway.json`.
Set build variable `VITE_API_URL` to the public API service URL. The Mini App must be served over HTTPS and its URL must be configured as `WEBAPP_URL` in the bot service.

## Important
- Set the branch explicitly to `feature/initial-project` for all three services.
- Do not deploy `main`; it does not contain the application code.
- Railway may bill for running services and PostgreSQL. Check the estimated cost before enabling paid resources.
- A successful deployment is not proof that TolovGo is production-ready. Verify the merchant API response and webhook signature protocol, then complete a test payment before accepting customer payments.
- Do not paste secrets into GitHub files, commits, or chat.
