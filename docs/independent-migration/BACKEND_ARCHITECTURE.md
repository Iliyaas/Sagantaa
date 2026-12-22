# Independent Backend Architecture — Staging Blueprint

Status: architecture specification only. No backend code, database, hosting service, or production connection has been created by this document.

## 1. Deployment boundary

- The existing Telebot Creator (TBC) bot remains the live production system and source of truth.
- All development and testing happen on GitHub branch `independent-staging`.
- The independent backend must use its own staging bot configuration, database, environment variables, and Monetag callback configuration.
- The staging frontend must not send requests to the current TBC webhook. Do not perform functional tests until that route is replaced with a staging API.
- Do not import user backups into any public or production database.

## 2. Proposed components

| Component | Responsibility |
| --- | --- |
| Static Mini App frontend | Existing user interface, Telegram WebApp initialization, language selector, school workflows, timetable UI, and exports. |
| FastAPI application | HTTPS API, request validation, authentication middleware, authorization, business services, and response compatibility. |
| Database layer | Raw source snapshot plus normalized application tables; transaction-safe writes and migrations. |
| Background worker (only if required) | Long-running timetable jobs and other work that should not hold an HTTP request open. |
| Telegram Bot API adapter | Private-chat PDF delivery and bot notifications using a staging bot token initially. |
| Monetag adapter | Reward preparation, callback verification, idempotent crediting, and daily limits. |
| Object/file storage (if required) | Generated exports and temporary files, with access controls and expiry. |

## 3. Suggested backend module boundaries

- `app/main.py`: FastAPI startup and router registration.
- `app/config.py`: environment-based configuration; no secrets committed to Git.
- `app/auth/telegram.py`: Telegram Mini App `initData` signature and freshness verification.
- `app/auth/dependencies.py`: authenticated-user dependency.
- `app/api/`: versioned HTTP routes and compatibility response envelope.
- `app/services/schools.py`: school creation, joining, membership, and school settings.
- `app/services/users.py`: roles, teacher links, permissions, and user administration.
- `app/services/entities.py`: teachers, subjects, rooms, classes, sections, and curriculum.
- `app/services/timetable.py`: generation jobs, validation, approval, manual slot edits.
- `app/services/rewards.py`: points, reward events, daily limits, and duplicate prevention.
- `app/services/exports.py`: CSV, Excel, PDF generation and Telegram delivery.
- `app/services/tutorials.py`: tutorial/category management and view statistics.
- `app/repositories/`: database reads/writes isolated from business logic.
- `app/models/`: validated request/response and persistence models.
- `migrations/`: versioned, reviewed database schema changes.
- `tests/`: authentication, authorization, compatibility, data-integrity, and workflow tests.

These are proposed boundaries, not files already present in the repository.

## 4. HTTP and frontend compatibility

The frontend currently sends JSON requests with an `action` field and signed Telegram `init_data`. The independent API should initially provide a compatibility adapter for the existing action names rather than forcing a frontend rewrite.

- Preserve the frontend's expected outer response envelope and inner `result` object.
- Preserve existing action names and required fields until each action has been mapped and tested.
- Preserve error semantics where the frontend depends on them.
- Maintain a complete action-to-route/service mapping before implementation.
- Do not accept a client-provided Telegram ID, role, or school ID as proof of identity or authorization.

The action inventory must cover both actions called by the frontend and backend-only actions before feature parity can be claimed.

## 5. Authentication and data isolation

1. Receive Telegram `initData` over HTTPS.
2. Verify its signature server-side using the staging bot token held in a secret manager/environment variable.
3. Enforce the existing maximum age policy (24 hours) unless a separately reviewed change is approved.
4. Derive the Telegram user ID from verified Telegram data.
5. Resolve school membership and role from the server-side database.
6. Apply authorization checks on every protected operation.
7. Scope every school query by the authenticated user's verified membership.

The bot token, database password, webhook credentials, and Monetag secrets must never appear in source files, logs, Git history, or frontend JavaScript.

## 6. Database choice and portability

- Keep the database access layer independent of the HTTP routes and business services.
- SQLite may be used for local development and controlled import rehearsals.
- Before public multi-user deployment, evaluate PostgreSQL for concurrent writes, transaction behavior, backups, and hosting support.
- Use versioned migrations; never use destructive automatic schema recreation.
- Preserve the raw TBC snapshot append-only and build normalized records alongside it.
- All balance changes and reward-event writes must be atomic and idempotent.

The final production database choice is not yet made.

## 7. Timetable engine migration

- Inventory and port the existing timetable rules before changing the algorithm.
- Preserve supported school-day and period ranges and avoid hard-coded class/lesson limits.
- Preserve generation job lifecycle: start, step, finish, validation, and approval.
- Preserve teacher, class, room, availability, subject-frequency, and adjacency constraints.
- Add regression fixtures for known historical cases, including the reported 300/300 placement case with duplicate same-subject/day violations.
- Do not claim the historical timetable issue is fixed until a regression test proves it.

## 8. Rewards and Monetag

- Preserve the 500-point valued-ad reward, maximum 10 rewarded ads per day, and 5,000-point PDF cost.
- No lifetime balance cap; unused points carry forward.
- Do not expose ad-watch counts or lifetime-earned totals in the Rewards UI.
- Implement one atomic idempotency key per reward event so callback and client confirmation cannot double-credit.
- Preserve pending/completed reward markers and daily counters during import.
- Credit only after the configured valued event is verified; never trust a browser success message alone.
- Test using a separate staging zone/configuration and test account before any production integration.

## 9. Exports and Telegram delivery

- Preserve whole-school PDF output, CSV/Excel exports, and current user-facing flows.
- Preserve the 5,000-point PDF charge and charge only once for a successful eligible operation.
- Telegram PDF delivery must use the staging bot in staging tests.
- Keep temporary files private and delete them according to a defined retention policy.

## 10. Required gates before implementation or cutover

1. Complete the backend-only action inventory and frontend contract map.
2. Agree the database and hosting choices.
3. Implement the API skeleton and automated tests on the staging branch.
4. Configure a separate staging bot and backend secrets.
5. Import the backup snapshot into a private staging database and reconcile all source counts and discrepancies.
6. Run read-only parity checks, then controlled synthetic-account write tests.
7. Complete feature-by-feature acceptance testing with the owner.
8. Prepare a rollback plan and obtain explicit approval before any production migration or cutover.

## 11. Explicitly not done

This document does not create an API, database, worker, bot, Monetag integration, or hosting deployment. No user data has been imported. No TBC records, webhook, bot settings, or live user experiences have been changed.
