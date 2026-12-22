# Sagantaa independent backend foundation

This is an isolated FastAPI scaffold on the `independent-staging` branch. It is not connected to the live Telebot Creator webhook and does not yet implement the existing Sagantaa business API.

## Run locally

1. Create a Python virtual environment.
2. Install dependencies: `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env`.
4. Set a dedicated staging bot token and staging PostgreSQL URL only when ready.
5. Start: `uvicorn app.main:app --reload --app-dir .` from this directory.

The liveness endpoint is `/health/live`. Readiness is `/health/ready` and requires a reachable database. Telegram identity verification is `/api/v1/auth/telegram`.

## Safety

- Never put production bot tokens, live webhook URLs, database credentials, or backup exports in this directory.
- Never point this scaffold at the live database or live TBC webhook.
- Authentication verifies Telegram initData only; it does not create accounts or sessions.
- No tables are created and no migrations run automatically.
- No existing frontend file has been changed.
- This scaffold is not feature-complete and must not be used by real users.

## Next implementation gates

1. Add automated unit tests for Telegram signature verification and expiry.
2. Define a compatibility response envelope and contract tests.
3. Implement a read-only schema adapter for synthetic fixture data.
4. Inventory every existing backend action and map it to independent routes/services.
5. Implement the database schema and migrations only after review; never auto-import production data.
