# Existing API Action Inventory and Frontend Contract Map

Status: read-only inventory based on the current TBC `api` command and the Mini App frontend source. This document is a migration checklist, not an implementation. The live TBC API was only inspected; no production command or data was changed.

## Safety and scope

- Source system: Telebot Creator bot `53311563`.
- Independent work branch: `independent-staging`.
- The TBC API remains the production source of truth.
- Do not call production write actions for migration tests.
- The independent staging frontend must be configured to a staging API before functional testing.
- Preserve request fields, response envelopes, authorization rules, validation behavior, and side effects.

## Frontend-called actions

The current frontend source calls or dynamically constructs the following action families. These are the first compatibility targets:

| Action / family | Purpose | Migration notes |
| --- | --- | --- |
| `state` | Load current school/application state | Preserve returned school, teachers, subjects, rooms, classes, sections, curriculum, timetables, users, current user, conflicts, invite, and school ID fields. |
| `school.create` | Create a school | Preserve validation, initial settings, owner role, membership/registry behavior. |
| `school.join` | Join an existing school by invite | Preserve invite validation and membership isolation. |
| `settings.save` | Save school settings | Preserve all existing school configuration fields. |
| `entity.create` | Create teacher/subject/class/section and related entities | Preserve entity type schemas and dependencies. |
| `entity.update` | Update an entity | Backend action; include in compatibility even if current frontend path is indirect. |
| `entity.delete` | Delete an entity | Preserve dependency checks and authorization. |
| `classes.seed` | Seed classes | Confirm exact payload/response contract from source before porting. |
| `room.save`, `rooms.seed` | Save/seed rooms | Preserve room type/capacity and constraints. |
| `subject.save`, `subjects.seed` | Save/seed subjects | Preserve weekly lesson and distribution settings. |
| `curriculum.save` | Save curriculum | Preserve grade/section subject allocations and lesson requirements. |
| `slot.set`, `slot.move` | Manual timetable edits | Preserve teacher, room, section, day, period and subject validation. |
| `timetable.clear` | Clear timetable data | Preserve exact authorization and scope. Never invoke on production during tests. |
| `timetable.generate` | Generate a timetable directly | Preserve current generation options and constraints. |
| `timetable.job.start` | Start batched generation | Preserve job ID and progress response. |
| `timetable.job.step` | Advance a generation job | Preserve batching and conflict handling. |
| `timetable.job.finish` | Finish a generation job | Preserve preview behavior; generation does not automatically mean approval/save. |
| `timetable.approve` | Validate and approve/save generated preview | Preserve validation gates and approval behavior. |
| `timetable.validate` | Validate schedule | Preserve complete conflict/constraint report. |
| `print.data` | Retrieve print-ready timetable data | Preserve whole-school output and data shape. |
| `print.pdf` | Generate PDF data | Preserve layout/options, point cost, and charge timing. |
| `print.send` | Send PDF to Telegram | Preserve delivery, insufficient-points behavior, duplicate prevention, and successful-send accounting. |
| `export.*` | CSV/Excel/PDF export family | Enumerate exact subtypes and response shape from frontend/backend before porting. |
| `rewards.balance` | Read point balance | UI should show balance and PDF target only; do not expose ads-watched or total-earned stats. |
| `rewards.prepare` | Prepare rewarded-ad session | Preserve 500 points/ad, 10/day limit, pending marker and expiry. |
| `rewards.credit` | Confirm/credit rewarded ad | Must be idempotent and compatible with Monetag callback race. |
| `language.get`, `language.set` | Read/save language preference | Preserve English, Afaan Oromoo and Amharic (en/om/am). |
| `tutorial.list`, `tutorial.view` | List active tutorials and count views | Preserve categories, localized titles/descriptions, thumbnails and active state. |
| `tutorial.admin.list` | Owner tutorial management list | Owner-only. |
| `tutorial.save`, `tutorial.delete` | Tutorial CRUD | Owner-only; preserve YouTube URL parsing and multilingual fields. |
| `tutorial.category.save`, `tutorial.category.delete` | Tutorial category CRUD | Owner-only; prevent deleting categories still in use. |
| `tutorial.stats` | Tutorial statistics | Owner-only. |
| `usage.stats` | Owner usage dashboard | Preserve Africa/Addis_Ababa daily, monthly, yearly and lifetime generated/downloaded counters and daily login count. |
| `users.delete`, `users.link`, `users.permit`, `users.setrole` | User administration | Preserve owner/admin checks, role hierarchy, teacher/section linking and permission rules. |

## Backend-advertised or backend-only actions

The API ping/action list and inspected handler paths also identify these actions. They must not be dropped simply because the current frontend does not visibly call them in the inspected UI:

- `ping`, `whoami`
- `school.info`, `school.leave`
- `users.list`
- `entity.update`
- `slot.clear`
- `lesson.check`, `lesson.save`
- `conflicts`
- `wipe` (dangerous owner-only operation; preserve only if required, never use in migration/testing)

Some actions may be legacy, diagnostic, or reachable through alternate frontend paths. Confirm actual callers and expected contracts before deciding to deprecate anything.

## Authorization and identity contract

- Verify signed Telegram Mini App `init_data` server-side before deriving the Telegram user ID.
- Keep the existing maximum initData age of 24 hours unless a separate security review approves a change.
- Resolve the school from verified Telegram identity and server-side membership; never trust a client-provided school ID.
- Preserve owner/admin/teacher/student role behavior and permission checks.
- Keep tutorial and usage dashboard owner-only rules.
- Maintain per-user/per-school data isolation.

## Important side-effect contracts

1. School creation can change the creator's membership mapping; test only with synthetic staging accounts.
2. School join/leave and user role/link/delete operations modify membership or user records; never test against live users.
3. Timetable generation uses a start/step/finish job flow and an approval step; preserve intermediate job state.
4. PDF actions use a 5,000-point cost and Telegram delivery. Preserve charge timing and duplicate-request protection.
5. Rewarded ads credit 500 points per valued event, up to 10 per Addis Ababa calendar day. No lifetime cap; balances carry forward.
6. Reward client confirmation and Monetag postback can race. The independent implementation needs one atomic idempotency mechanism.
7. Usage statistics increment as actions complete; preserve the distinction between generated and downloaded.
8. Tutorial views mutate view counters; admin tutorial CRUD mutates shared bot-level content.

## Known source-side constraints to preserve

- Timetable supports configurable school days and periods/day; do not introduce fixed six-class, six-period, or 180-lesson limits.
- Generation job batching supports larger schedules.
- Existing validator checks teacher/class/room conflicts, closed slots, room capacity/type/block, teacher unavailability, subject daily frequency/adjacency, and over-cap constraints.
- The known historical duplicate-subject-per-day issue (reported in a 300/300 placement case) remains a regression-test requirement; this inventory does not claim it is fixed.
- Preserve existing PDF/Excel/CSV behavior and Telegram delivery workflow.

## Mapping status

| Area | Inventory status | Porting status |
| --- | --- | --- |
| Authentication / identity | Existing behavior inspected | Not implemented |
| School lifecycle / membership | Action names and core behavior inspected | Not implemented |
| Entity and curriculum CRUD | Action families inventoried | Not implemented |
| Timetable generation / validation | Main action flow and constraints inventoried | Not implemented |
| Rewards / Monetag | Main flow and limits inventoried | Not implemented |
| PDF / Telegram delivery | Main actions and point cost inventoried | Not implemented |
| CSV / Excel exports | Family identified; exact subtype map remains to be confirmed | Not implemented |
| Language preferences | Actions and supported languages inventoried | Not implemented |
| Tutorials | CRUD/list/view/stats actions inventoried | Not implemented |
| Usage dashboard | Owner-only counters inventoried | Not implemented |
| User roles and permissions | Action families and key checks inventoried | Not implemented |
| Backend-only/legacy actions | Names inventoried; caller and exact contract review remains | Not implemented |

## Next required technical step

Create a machine-readable action contract catalogue from the complete frontend and API source: for each action record request fields, response fields, authorization, read/write classification, source data keys, and side effects. Then use that catalogue to implement and test the independent API in staging. Do not claim feature parity until every required action has a passing contract test.
