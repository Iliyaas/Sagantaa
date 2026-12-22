# Hosting and Environment Architecture — Independent Sagantaa

Status: hosting plan and provider evaluation only. No cloud account has been created, no service has been provisioned, and no deployment or billing has started.

## 1. Production safety boundary

- Keep the current Telebot Creator bot live and unchanged.
- Use the GitHub branch `independent-staging` for all implementation.
- Create distinct staging and production environments.
- Do not point the existing production Mini App or bot to the new backend until the owner explicitly approves a tested cutover.
- Never commit API keys, bot tokens, database URLs, webhook secrets, backup JSON files, or personal user data.
- Set monthly spending alerts and hard resource limits where supported before enabling paid services.

## 2. Hosting requirements

The independent system needs:
- An always-available HTTPS FastAPI service.
- A persistent PostgreSQL database with automated backups and a tested restore process.
- A static frontend host or CDN.
- Separate staging and production environment variables and secrets.
- Secure logs, health checks, error monitoring, and database migration controls.
- Optional background worker for long timetable-generation jobs if request/response processing is insufficient.
- A private object-storage location only if generated PDF/export files need persistent storage.

GitHub Pages can serve static files, but it cannot run the FastAPI backend or host a persistent production database.

## 3. Provider evaluation (prices checked 2026-12-22; verify before purchase)

### Fly.io
- Usage-based compute. Published shared CPU examples include 256 MB at about $2.19/month and 512 MB at about $4.39/month.
- Developer Managed Postgres is listed at $4/month, but it can pause when no client is connected and is intended for development/small use.
- Managed Postgres Basic is listed at $38/month; storage is additional.
- Africa egress is listed at $0.12/GB.
- Advantage: flexible deployment and a possible existing GitHub workflow.
- Tradeoff: production managed PostgreSQL makes the starting bill materially higher; budget for compute, database, storage, and egress.

### Render
- Supports Python web services and managed PostgreSQL.
- Published small web service compute starts at $7/month.
- Published PostgreSQL options include a small 256 MB tier at $6/month and a 1 GB tier at $19/month; storage and plan limits must be checked at provisioning.
- Advantage: straightforward GitHub-connected deploys and app/database services in the same region.
- Tradeoff: low tiers are constrained; choose a database size based on real workload and verify backup/retention details.

### Railway
- Usage-based hosting with a $5/month Hobby minimum usage and a Free tier intended for small apps that can sleep.
- Supports PostgreSQL services and GitHub-based deployment.
- Advantage: simple deployment and usage-based resource sizing.
- Tradeoff: variable monthly usage; configure budget alerts and confirm persistent-volume/database backup behavior.

### Supabase
- Managed PostgreSQL service. Published Pro plan starts at $25/month and includes daily backups stored for 7 days.
- Free projects can pause after inactivity and have small database/storage limits, so the Free tier is not the recommended production database for this always-on school application.
- Advantage: managed Postgres and database tooling.
- Tradeoff: placing the application and database in different regions can add latency and egress costs.

Provider prices and features are subject to change. These are published starting prices, not a quote or a guarantee of the final monthly bill.

## 4. Recommended approach

Use a two-step decision rather than provisioning immediately:

**Staging:** Start with a low-cost, isolated staging environment. Candidate: Render small Python web service plus a small managed PostgreSQL instance, or Fly.io compute plus a development database strictly for non-production testing. Use synthetic accounts and synthetic school records only.

**Production:** Before migration, choose a production-grade PostgreSQL tier with automated backups and a verified restore procedure. Keep the application and database in the same provider region where possible. For Fly.io, do not mistake the $4 pausing Developer database for a high-availability production database. For Render, confirm the selected database's backup and retention policy before purchase.

The final provider is intentionally not selected in this document. The owner must approve the provider and recurring budget before any paid resource is created.

## 5. Environment separation

### Staging
- Separate staging bot token (never production token).
- Separate staging API hostname.
- Separate staging database and credentials.
- Separate Monetag test configuration/zone if available.
- Synthetic test Telegram accounts and generated fixture data.
- No connection to the live TBC webhook or live production database.
- No production user exports unless the owner separately approves a private staging import after security controls are ready.

### Production (future)
- Separate production bot token and backend secrets.
- Production database with restricted network access and encrypted backups.
- Explicit deployment approval and rollback plan.
- DNS/custom domain and TLS.
- Monitoring, backup verification, restore drills, and spending alerts.

## 6. Network and security design

- Public internet: Mini App frontend -> HTTPS API only.
- API -> PostgreSQL through private networking or TLS-encrypted connections with restricted access.
- Telegram Bot API and Monetag callbacks -> backend HTTPS endpoints.
- Never expose database ports publicly without strict allowlisting and authentication.
- Store secrets in provider secret/environment settings, not GitHub source files.
- Use least-privilege database credentials; separate migration credentials from runtime credentials.
- Redact Telegram IDs, initData, tokens, reward identifiers, and personal data from logs.
- Rate-limit authentication and reward endpoints.
- Use health/readiness endpoints without revealing environment variables or database credentials.

## 7. Backup and recovery requirements

- Automated database backups with a documented retention period.
- Separate encrypted backup copy outside the primary database service.
- Regular restore test into an isolated database.
- Point-in-time recovery where supported and affordable.
- Document Recovery Point Objective (maximum acceptable data loss) and Recovery Time Objective (maximum acceptable downtime) before production.
- Keep original TBC export files private and immutable.
- A successful backup is not proven until a restore test has succeeded.

## 8. Cost-control checklist

Before provisioning any paid resource:
1. Owner approves provider, region, database tier, and maximum monthly budget.
2. Confirm payment method availability from the user's country and applicable provider restrictions.
3. Set budget notifications and usage alerts.
4. Confirm backup, storage, egress, and overage charges.
5. Confirm whether free services sleep, pause, expire, or delete data.
6. Confirm cancellation and data-export process.

## 9. Deployment sequence

1. Build and test backend locally/CI without production credentials.
2. Create staging resources only after owner approval.
3. Deploy staging API and staging frontend.
4. Run health checks and contract tests using synthetic data.
5. Perform private backup import rehearsal only after database security and reconciliation tooling are ready.
6. Test backup restore, authentication, school isolation, timetable workflows, rewards, exports, and Telegram PDF delivery.
7. Obtain explicit approval before creating/activating production resources.
8. Plan cutover separately with a final fresh backup, reconciliation, rollback window, and owner approval.

## 10. Not done

No hosting provider has been selected or authorized. No cloud resources, database, domain, bot, or webhook have been created or changed. No data has been uploaded to a hosting provider. The existing TBC bot remains the live system.
