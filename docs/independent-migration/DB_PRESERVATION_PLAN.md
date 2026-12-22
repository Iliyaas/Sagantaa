# Independent Hosting Migration — Database Preservation Plan

Status: planning document only. This file does not implement a database, import data, or change the live Telebot Creator bot.

## Safety boundary

- Keep the existing Telebot Creator bot and its data live and unchanged.
- Work only on the `independent-staging` branch until the owner explicitly approves any later step.
- Never run staging tests against the live Telebot Creator webhook.
- Do not reset, delete, overwrite, or migrate production records.
- Keep exports and secrets private. Never commit bot tokens, webhook URLs, credentials, or user backup files.

## Compatibility-first import strategy

1. Create a private, empty staging database.
2. Import every source record into an append-only raw-record table, preserving its original key, source file, payload, and timestamp.
3. Build normalized/index tables from the raw snapshot without discarding the raw copy.
4. Reconcile counts, identifiers, relationships, and balances before enabling application writes.
5. Test only with staging credentials, staging bot configuration, and synthetic/test accounts.
6. Consider production migration only after a documented reconciliation and explicit owner approval.

## Proposed logical tables

| Table | Purpose |
| --- | --- |
| `import_batches` | Source file, export timestamp, receipt timestamp, checksum, and import status. |
| `raw_tbc_records` | Immutable source records with batch, source key, source type, source timestamp, original JSON payload, and payload hash. |
| `schools` | Derived school index; retain the original school record in raw storage. |
| `school_registry_entries` | Registry entries, including entries that do not resolve to a school record. |
| `school_memberships` | Derived Telegram-user-to-school mappings, retaining source references. |
| `telegram_roster_entries` | Original roster rows, including duplicate Telegram IDs; do not silently deduplicate. |
| `user_resources` | Resource balance snapshots, including the exported `sagantaa_points` rows. |
| `reward_events` | New independently recorded reward/credit events; do not invent historical events from balance snapshots. |
| `user_preferences` | Language and other user preference records. |
| `usage_statistics` | Existing usage and daily login counters, preserving source values. |
| `tutorial_categories`, `tutorials` | Tutorial content and category records. |
| `print_records` | Print/send tracking records, preserving original source data. |

## Data that must remain intact

Preserve Telegram IDs, schools, teachers, subjects, rooms, classes, sections, curriculum, timetables, users, roles, permissions, memberships, invite codes, language preferences, usage counters, reward balances, reward limits, pending/completed reward markers, tutorials, and print/export records.

Keep unrecognized and legacy records in `raw_tbc_records`; do not discard them merely because no normalized table exists yet.

## Authentication and authorization requirements

- Verify Telegram Mini App `initData` on the server using the bot token stored only in the backend secret manager/environment.
- Preserve the current 24-hour freshness policy unless a separately reviewed security change is approved.
- Derive the Telegram user identity from verified `initData`; never trust a browser-supplied Telegram ID or school ID.
- Resolve school membership and role permissions on the server for every protected action.
- Keep staging bot credentials and production credentials completely separate.

## Reconciliation checklist

- Record source file checksums and export timestamps.
- Compare raw record counts and source keys across all backup files.
- Preserve duplicate roster entries for investigation.
- Investigate registry entries without matching school records and school records absent from the registry.
- Reconcile nested school entity counts and memberships.
- Import points balances exactly as exported; do not create zero-balance rows for absent users.
- Preserve pending/completed Monetag reward markers and daily limits.
- Verify that no historical reward transactions are fabricated from current balances.
- Produce a discrepancy report before any cutover decision.

## Not yet implemented

No independent backend, database, data import, authentication service, hosting deployment, or production cutover is performed by this document. The existing live bot remains the source of truth until the owner explicitly approves a verified migration.
