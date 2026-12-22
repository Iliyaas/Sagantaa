# Database Schema and Backup Reconciliation Specification

Status: schema and validation specification for private staging. This document is not an executed database migration. No database has been created and no backup has been imported.

## 1. Non-negotiable preservation rules

- The Telebot Creator bot remains live and unchanged.
- Keep the original exports private; never commit JSON backup files, Telegram IDs, balances, tokens, webhook URLs, or other secrets to this repository.
- Import into a new, private staging database only.
- Preserve every source record, including duplicates, legacy records, unknown keys, and records that do not resolve to a related entity.
- Do not infer missing user-resource rows or fabricate historical reward transactions.
- Do not run destructive schema resets or overwrite imported source payloads.
- All derived/normalized tables must be reproducible from the preserved raw snapshot.

## 2. Source snapshot facts to reconcile

The available backup snapshot was exported on 2026-12-22. The following are observed snapshot counts, not guarantees about the current live TBC state:

| Source area | Observed snapshot |
| --- | ---: |
| Export metadata: all-time users | 5,160 |
| Telegram roster rows | 5,160 |
| Unique Telegram IDs in roster | 5,155 |
| Duplicate Telegram IDs in roster | 5 IDs appear more than once |
| Bot-level records | 3,143 |
| School records with `tt_school_*` keys | 2,764 |
| School registry entries | 2,743 |
| School records absent from registry | 21 |
| Legacy `tt_db` records | 1 |
| Monetag pending reward records | 31 |
| Monetag completed reward records | 56 |
| Daily reward-limit records | 10 |
| Reward statistics records | 5 |
| Language preference records | 82 |
| Tutorial/category records | 0 in this snapshot |

Nested school-record totals observed:

| Nested collection | Total rows across school records |
| --- | ---: |
| Teachers | 3,874 |
| Subjects | 3,747 |
| Rooms | 744 |
| Classes | 3,264 |
| Sections | 3,264 |
| Curriculum entries | 3,264 |
| Timetables | 662 |
| School user memberships | 2,745 |
| Admins | 0 |
| Sessions | 0 |

Non-empty school-record counts observed:
- Teachers: 1,125 schools.
- Subjects: 614 schools.
- Classes, sections, and curriculum: 729 schools.
- Memberships: 2,745 schools.
- Timetables: 142 schools.
- Rooms: 161 schools.

A separate owner-exported `sagantaa_points` resource snapshot contained 5 rows for 5 distinct Telegram users: 3 positive balances, 2 zero balances, and 3,000 total points. This is a separate resource export, not a complete user roster. Do not create zero-balance rows for users absent from it.

## 3. Recommended relational model

### Import provenance

**`import_batches`**
- `id` UUID primary key
- `source_name` text
- `source_exported_at` timestamp with time zone, nullable
- `received_at` timestamp with time zone
- `sha256` text
- `status` text (received, validated, imported, rejected)
- `notes` text, nullable

**`raw_tbc_records`**
- `id` UUID primary key
- `import_batch_id` UUID foreign key to import_batches
- `source_file` text
- `source_ordinal` bigint
- `source_key` text, nullable
- `source_record_type` text, nullable
- `source_timestamp` text, nullable (retain original representation)
- `payload_json` JSON/JSONB (exact logical JSON payload)
- `payload_sha256` text
- Unique constraint on (`import_batch_id`, `source_file`, `source_ordinal`)
- Indexes on (`source_key`) and (`source_record_type`)

Raw records are append-only. If a source record is malformed or unrecognized, retain the original bytes in a protected quarantine object and record its checksum and import error; do not silently skip it.

### Derived school indexes

**`schools`**
- `id` text primary key (preserve source school identifier)
- `source_record_id` UUID foreign key to raw_tbc_records
- `school_name` text, nullable
- `normalized_data` JSON/JSONB
- `created_at` / `updated_at` timestamps, nullable

**`school_registry_entries`**
- `id` UUID primary key
- `source_record_id` UUID foreign key to raw_tbc_records
- `source_school_id` text
- `registry_payload` JSON/JSONB
- Do not require a matching `schools` row; unmatched entries must remain visible for reconciliation.

**`school_memberships`**
- `id` UUID primary key
- `source_record_id` UUID foreign key to raw_tbc_records
- `school_id` text
- `telegram_user_id` text
- `membership_payload` JSON/JSONB
- Preserve source duplicates until a documented reconciliation decision is made.

### Telegram roster and resources

**`telegram_roster_entries`**
- `id` UUID primary key
- `source_record_id` UUID foreign key to raw_tbc_records
- `telegram_user_id` text
- `roster_payload` JSON/JSONB
- No unique constraint on Telegram ID; duplicate source entries are part of the evidence.

**`user_resources`**
- `id` UUID primary key
- `import_batch_id` UUID foreign key to import_batches
- `resource_name` text
- `telegram_user_id` text
- `balance` numeric(20,0)
- `source_payload` JSON/JSONB
- Unique constraint on (`import_batch_id`, `resource_name`, `telegram_user_id`) only if verified by source semantics; otherwise retain multiple rows and reconcile explicitly.

**`reward_events`** (for new staging events only)
- `id` UUID primary key
- `telegram_user_id` text
- `event_key` text unique
- `event_type` text
- `points_delta` bigint
- `source` text
- `status` text
- `created_at` timestamp with time zone
- `metadata` JSON/JSONB
- Do not manufacture historical event rows from a current balance snapshot.

### Preferences, statistics, tutorials and print records

- `user_preferences`: source record reference, Telegram user ID, preference key/value, original JSON.
- `usage_statistics`: source record reference, metric key, period key, numeric value, original JSON.
- `tutorial_categories`: source record reference, category ID, localized names, order, original JSON.
- `tutorials`: source record reference, tutorial ID, YouTube URL/video ID, localized titles/descriptions, category ID, thumbnail, active flag, order, original JSON.
- `print_records`: source record reference, tracking key, Telegram user ID if available, payload JSON.
- Keep all unclassified source records in `raw_tbc_records` even if no derived table is currently defined.

## 4. Import process

1. Receive the backup files into private staging storage.
2. Compute SHA-256 checksums and record file sizes and source timestamps.
3. Parse each file without modifying the original.
4. Store each source record with source file and ordinal in `raw_tbc_records`.
5. Compare per-file record counts and source keys with the source files.
6. Build derived indexes in a separate transaction from raw records.
7. Import the separate `sagantaa_points` export as its own source batch.
8. Generate a reconciliation report with matched, unmatched, duplicate, malformed, and unknown records.
9. Keep the staging database read-only until the owner reviews the report.
10. Only after review, enable synthetic-account write tests in staging.

The importer must be idempotent per source batch/checksum. Re-running the same batch must not duplicate derived records or resource balances. A different export snapshot must create a new batch, not overwrite the old one.

## 5. Required reconciliation checks

### File integrity
- Confirm every expected file is present.
- Verify checksum and parseability.
- Verify all source record counts against the original exports.
- Confirm no backup or secret file was committed to Git.

### Roster
- Preserve all 5,160 roster rows.
- Confirm 5,155 unique IDs.
- Preserve the five duplicated IDs as separate source rows and produce a private duplicate report.
- Do not deduplicate until the source meaning of each duplicate is understood.

### School records and registry
- Confirm 2,764 school records and 2,743 registry entries.
- Produce a report for the 21 school records not found in the registry.
- Also report registry entries that do not resolve to a school record.
- Preserve all memberships and school payloads regardless of match status.
- Reconcile nested counts for teachers, subjects, rooms, classes, sections, curriculum, timetables, and users.

### Rewards
- Preserve pending and completed Monetag markers and daily-limit records.
- Import all five points resource rows exactly as exported.
- Confirm the three positive balances sum to 3,000 points.
- Do not add points based on ad statistics or infer missing balances.
- Do not convert current balances into fabricated reward transactions.
- Test duplicate callback/client confirmation handling only with synthetic staging events.

### Preferences and statistics
- Preserve all 82 language preference records and validate values against supported languages (en, om, am); retain unsupported raw values for investigation rather than dropping them.
- Preserve usage counter keys and values exactly.
- Preserve timezone semantics (Africa/Addis_Ababa) in the application layer.

### Application-level integrity
- Verify school membership isolation using synthetic accounts.
- Verify role/permission checks for owner, school admin, teacher, and student.
- Verify timetable generation and validation regression cases.
- Verify PDF charge timing, duplicate protection, and Telegram send behavior using staging credentials only.
- Verify CSV/Excel/PDF exports against representative staging fixtures.

## 6. Reconciliation report format

The private report should include:
- Import batch IDs and checksums.
- Source file count versus imported raw-record count.
- Per-prefix/key counts.
- Duplicate identifiers with source file/ordinal references.
- Unmatched registry and school references.
- Nested entity count comparisons.
- Resource balance row counts and totals.
- Malformed or unknown records.
- Importer warnings and errors.
- Final pass/fail status for each check.

Do not include full Telegram IDs, balances by user, secrets, or raw personal data in public GitHub reports.

## 7. Open decisions before executable migrations

- Confirm production database provider and PostgreSQL version.
- Confirm staging and production hosting providers.
- Confirm private backup/object storage and retention policy.
- Confirm whether the source export contains exact raw record bytes or parsed JSON representations; preserve source files separately regardless.
- Confirm uniqueness semantics for school IDs, membership mappings, and resource rows from the source behavior.
- Confirm whether all current production data has been captured in the supplied snapshot before any migration date is selected.

## 8. Explicitly not done

No SQL migration has been executed. No database or hosting service has been provisioned. No user records, points, or school data have been imported. No live TBC data, bot configuration, commands, or webhook have been changed.
