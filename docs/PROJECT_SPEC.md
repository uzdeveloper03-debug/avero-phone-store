# AVERO specification

Uzbekistan smartphone shop; Russian/Uzbek; UZS. Telegram bot welcome: Bizning magazinga xush kelibsiz! Telefon tanlash uchun pastdagi tugmani bosing! Buttons: Магазин (Mini App), Поддержка (configured URL). Mini App tabs: Главная, Рассрочка, Заказы; premium dark UI, search, categories, blue-violet accents.

Products: brand, model, photos, color, storage, RAM, new/used condition, description, variant prices; do not track stock quantity. Checkout collects name, phone, address. Immediate purchase or 12-month store installment. Admin reviews installment applications/documents and sets down payment; statuses Ожидается, Подтверждена, Отказано. Create order only after confirmed down payment. Show schedule, payments, outstanding balance. Reminders 3 days before and on due date; overdue admin alert; no penalties/extra charges. Orders statuses: Ваш товар собирается, Передан курьеру, Доставлено.

Payment: TolovGo hosted checkout is the online provider. Backend creates a checkout using POST /api/create with X-Api-Key, stores provider order ID and pay_url, verifies the signed X-Rox callback (HMAC-SHA256 with timestamp and webhook secret), then independently confirms GET /api/status/{order_id} before marking the order paid. The Mini App receives and opens pay_url. Manual transfer with receipt reviewed by admin remains a separate fallback. Never collect card number, expiry or CVV. Sensitive documents require lawful basis/consent, private encrypted storage, strict access, expiring URLs, audit, retention/deletion and incident response. Review Uzbekistan law and contract before production. Production gates: Telegram WebApp validation, verified admin auth, real provider, installment ledger/scheduler, private upload storage, deployment secrets and end-to-end tests.


## TolovGo configuration

Set `TOLOVGO_API_KEY`, `TOLOVGO_WEBHOOK_SECRET`, and `PUBLIC_API_URL` in the backend deployment environment. Use a TolovGo test key first; never commit credentials. The cashier must be approved and the callback URL must be publicly reachable over HTTPS. TolovGo checkout links expire after one hour. Production activation requires a live test payment and a verified callback against the deployed URL.
