# Availability removal: current local candidate contract

Date: 2026-12-11 (Asia/Saigon). Source baseline: d90b91a, branch
`feature/remove-availability-restructure-matching`, in `.local/availability-implementation`.
This is the locally verified candidate, not a statement that Production has adopted it.
**NOT READY TO PUBLISH: **Task06 exact-lock/audit/hosted gates and final Task07 acceptance remain open.
See [readiness](AVAILABILITY_REMOVAL_RELEASE_READINESS.md) for the release decision.

## Architecture and user flow

React/TypeScript owns presentation and request construction; FastAPI owns validation, authorization,
eligibility, scoring and acceptance transactions; PostgreSQL owns durable identities/snapshots.
No schedule-sharing toggle, timezone selector, weekday/time-slot editor or comparison-week label
remains in the candidate profile/onboarding/edit/Matching/Buddy flow. Existing profile preferences,
activities, matching opt-in, versions, avatar lifecycle and opposite-type/type-lock rules remain.
Removing this feature does not remove Event timezone/date handling or UTC auth/chat timestamps.

A verified, eligible, opted-in student reads ranked recommendations, chooses an invitation and awaits
recipient acceptance. Acceptance atomically creates the ACTIVE relationship, conversation and
notification intent. There is no automatic assignment or trained model. Existing pairs are
excluded in both orientations; one ACTIVE unordered pair does not mean only one Buddy per person.
New Match snapshots retain acceptance-time contributions; later profile edits do not change them.
Conversation ownership, chat persistence/retry/read state and realtime recovery rules are preserved.

## Four-signal scoring

| Signal / JSON key         | Weight | Similarity                                                        |
| ------------------------- | -----: | ----------------------------------------------------------------- |
| Interests / `interests`   |     40 | Jaccard of normalized catalog/custom identity sets                |
| Activities / `activities` |     35 | Same Jaccard rule                                                 |
| Study Program / `major`   |     20 | 1 for normalized, nonempty equality; otherwise 0                  |
| Language / `languages`    |      5 | 1 when any catalog/custom language identity overlaps; otherwise 0 |

Score =40*I+35*A+20*M+5*L. Catalog and custom identities have separate namespaces; language
proficiency is not a weight. Missing/empty signals contribute zero; weights never renormalize.
Missing Major caps a perfect remainder at 80; missing Activities at 65; both absent at 45. Interests/
languages and ready-avatar/profile requirements still belong to eligibility; the pure scorer's
zero behavior does not grant eligibility to an incomplete profile. Nationality/Home University
are not extra compatibility signals.

Example: I=1/4, A=1/2, M=1, L=1 gives 10+17.5+20+5=52.5, displayed 53. Exact `Fraction` totals determine
ranking; half-up rounding produces the displayed integer. Ties use profile UUID integer ascending.
Responses project similarities/points to six decimals. The bounded candidate pool is 500; loading 501
signals overflow rather than silent truncation. Pagination remains default 20/maximum 50.

Sources:[scorer](../../apps/api/app/services/matching_scoring.py),
[eligibility](../../apps/api/app/services/matching_eligibility.py),
[ranking](../../apps/api/app/services/matching_recommendations.py),
[identity normalization](../../apps/api/app/services/preference_identity.py).

## API and client contract

| Boundary                                | Candidate behavior                                                                                                                                 |
| --------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| GET `/api/profile`                      | Own-profile response has no `availability`; ORM does not select/map the old column                                                                 |
| PUT `/api/profile`                      | Allowlisted partial update requires `version`; obsolete `availability`, including null, is rejected with sanitized422 before applying other fields |
| Recommendations/invitation profile DTOs | No weekly schedule or reference week; safe selected profile data and four contributions only                                                       |
| GET `/api/matching/buddies`             | Stored four-signal explanation and integer score; membership/private no-store behavior retained                                                    |
| Frontend profile payload                | No obsolete field emitted; own-profile parsing does not hydrate a legacy schedule                                                                  |
| Matching/Buddy client parsing           | Strict four-signal explanation; legacy extras/week metadata rejected                                                                               |
| OpenAPI                                 | No WeeklyAvailability schemas or schedule/week properties in candidate profile/explanation contracts                                               |

Each explanation signal contains `similarity`, `weight`, `points`. Exact keys are
`interests`, `activities`, `major`, `languages`; there is no `reference_week_start`. Activities under
`preferences.preferred_activity_ids` and matching opt-in remain supported. CSRF, role/ownership,
version conflicts and existing private-media boundaries remain authoritative.

Sources:[profile schema](../../apps/api/app/schemas/profile.py),
[profile API](../../apps/api/app/api/profile.py),[matching DTOs](../../apps/api/app/schemas/matching.py),
[stored reader](../../apps/api/app/services/current_buddies.py),
[snapshot writer](../../apps/api/app/services/buddy_matches.py),
[client explanation](../../apps/web/src/features/matching/recommendation.ts),
[profile client](../../apps/web/src/features/profile/profile.ts),
[current Buddy client](../../apps/web/src/features/matching/current-buddy.ts).
The API README's physical-cleanup paragraph records the earlier Task04 boundary; the Task05
migration result and this dated contract supersede it for this local candidate. No apps/ files
were edited during this documentation-only task.

## Database transition and recovery

Source head is `0028_remove_availability`, after `0027_site_theme_tet`. ORM removal alone did not
remove stored data; the new forward revision converts every retained Match (including soft-deleted
rows), then drops only `ck_student_profiles_availability_object` and the physical profile column.
Current Match enum has ACTIVE only; no invented ENDED state was added. Identities, relationships,
unrelated rows/FKs/RLS/grants/triggers are preserved in the recorded local tests.

The frozen converter validates recognized legacy weights/points/week and numeric consistency,
reconstructs bounded Jaccard fractions from their six-decimal projection and calculates exact new
weights without consulting today's profiles. Malformed data or unexpected column dependencies
abort before rewrites. Already-converted four-signal snapshots validate idempotently. The upgrade
uses one online Alembic transaction and exclusive profile/Match locks; offline SQL is refused.
Five-second lock wait and sixty-second per-statement timeout are not a whole-migration SLA.

New code rejects unconverted legacy snapshots; do not deploy it independently onto old data.
Schema downgrade recreates an empty nullable column/check; it cannot recover schedules or original
scores. Protected original values/full backups, maintenance coordination and a verified recovery
operator are required before real-data migration. Targeted restore can preserve unrelated edits
only with stable identity/lifecycle coverage; new Matches have no original legacy score to restore.

**Recovery compatibility is separate from exact restoration.** The converter accepts already-four-
signal rows at the old head. Inference from source/tests: a byte-exact old-head backup may therefore
contain four-signal snapshots that older application code cannot read. Head0027 alone proves no
old-reader compatibility. Task05 verifies exact restoration and the new reader after conversion;
real restored-data acceptance with the intended recovery runtime remains open. Never fabricate
legacy schedules/points or infer rollback safety from downgrade success.

Semester export/restore uses the new model columns and head. Existing required-head checks plus
exact current column-list checks reject incompatible manifests before COPY. Old packages remain
inspectable; use matching old-code/head recovery environments rather than bypassing guards.

Sources:[0028](../../apps/api/alembic/versions/0028_remove_availability.py),
[Semester guard](../../apps/api/app/services/semester_database_backup.py),
[recovery/preflight](../operations/availability-removal-recovery.md),
[Task05 evidence](AVAILABILITY_REMOVAL_TASK_05_RESULT.md).

## Knowledge and evidence boundary

The packaged `website-matching` guide already describes40/35/20/5 in EN/DE, verified2026-12-11 for
local source. This does not attest to the deployed assistant/model/provider configuration.
Historical guide/decision/audit records stay intact; old schedule references there explain prior
behavior. Audit redaction keeps the obsolete key to avoid accidental private-data disclosure.
Other uses of availability (room/service status, route delivery, errors) are unrelated.

[Task06](AVAILABILITY_REMOVAL_TASK_06_RESULT.md): 1978 backend PASS, 1001 frontend PASS/102 files,
8 migrated PostgreSQL PASS; Pillow13 EXIF4 PASS included. Ruff, mypy354, backend package, frontend
format/lint/type/build and generated OpenAPI PASS. These are retained local results, not new tests
in Task07. Four other Python pins and11 frontend installed versions differ from locks; registry
DNS blocks fresh acquisition/advisory audits. Hosted CI/staging, real backup/recovery ownership,
provider/browser/device acceptance and separate coordinated release approval remain required.

Current guide source:[buddyweb-guide.json](../../apps/api/app/services/chatbot/data/buddyweb-guide.json).
[Task07 final review](AVAILABILITY_REMOVAL_TASK_07_RESULT.md) classifies inventory and open gates.
