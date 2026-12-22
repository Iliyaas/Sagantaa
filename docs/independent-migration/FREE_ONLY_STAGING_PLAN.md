# Zero-Cost Hosting Plan — Sagantaa Staging

Status: planning only. This plan respects a $0/month hosting budget. No provider account, cloud resource, database, domain, payment method, or deployment has been created or changed.

## 1. Important decision

A $0/month setup is suitable for development, demonstrations, and controlled staging tests. It is not a dependable production arrangement for a school application whose users rely on saved records and timetable generation.

The current Telebot Creator bot remains the live system. Do not move users or production traffic to free-tier hosting.

## 2. Possible zero-cost staging arrangement

### Frontend
- Keep the staging frontend in the GitHub repository.
- GitHub Pages can serve static frontend files at no monthly charge, subject to GitHub Pages limits and terms.
- The staging frontend must call only the staging API, never the live TBC webhook.

### FastAPI backend
- Render Free Web Service is a possible staging-only host.
- It spins down after 15 minutes without inbound traffic and may take about a minute to wake.
- Its filesystem is ephemeral; never store SQLite production data or user uploads on its local filesystem.
- It is not appropriate for a production app that needs reliable availability.

### PostgreSQL database
Two possible free database options:
- Neon Free: 1 GB storage per project, 100 compute-hours/month, 5 GB public network transfer/month, and compute automatically suspends after 5 minutes of inactivity. A manual snapshot is included; instant restore history is limited.
- Supabase Free: 500 MB database, 5 GB egress, and projects may pause after a week of low activity. Automatic database backups are not included on Free; manual exports are required.

For the initial staging proof-of-concept, Neon Free is a reasonable candidate, subject to account eligibility and current terms. Do not connect it to production records.

## 3. Why Render Free Postgres is not selected

Render Free Postgres is limited to 1 GB, expires 30 days after creation, and does not provide backups. It is unsuitable for holding the only copy of any important data.

## 4. Fly.io caution

Fly.io's current Free plan includes $5/month in usage credit, but a payment card is required to receive the recurring monthly credit. When the credit is exhausted, usage can move to pay-as-you-go. Therefore, it is not a guaranteed hard $0 ceiling and is not selected for this plan.

## 5. Recommended staging configuration

- Static frontend: GitHub Pages.
- FastAPI: Render Free Web Service, staging only.
- PostgreSQL: Neon Free, staging only.
- Use synthetic test data and test Telegram accounts.
- Store all credentials in provider environment settings; never in GitHub.
- Configure the frontend with a staging API base URL.
- Add a visible staging label so nobody mistakes it for the live app.
- Do not configure the production bot token, live webhook, or Monetag production secrets.
- Export the staging database regularly and keep private copies outside the provider.

## 6. Free-tier limits and operational risks

- Backend cold starts and temporary unavailability.
- Database compute suspension or project pause.
- Storage, compute-hour, bandwidth, and request limits.
- Free-tier terms and quotas can change.
- Free database plans may lack automated backups or point-in-time recovery.
- A provider may require identity verification or a payment method even where the selected tier is free.

A zero-cost staging setup must never be treated as the authoritative store for real school data.

## 7. Production gate

Before any real users or production records move, the owner must approve a sustainable production budget and a production-grade database with automated backups, restore testing, monitoring, and an availability plan. If the budget remains strictly $0, keep the TBC system live and use the independent environment only for development and testing.

## 8. Sources checked on 2026-12-22

- Render Free services and Postgres limitations: https://render.com/docs/free
- Neon Free plan limits: https://neon.com/docs/introduction/plans
- Supabase Free plan and backup limitations: https://supabase.com/pricing and https://supabase.com/docs/guides/platform/backups
- Fly.io Free plan and usage-credit behavior: https://fly.io/pricing/

Prices, limits, and terms may change; re-check them before creating any resource.

## 9. Not done

No service has been provisioned. No data has been uploaded to any provider. No deployment has happened. No production configuration, TBC code, bot token, webhook, or user record has been changed.
