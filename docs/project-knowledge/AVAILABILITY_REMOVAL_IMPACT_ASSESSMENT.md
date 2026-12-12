## 2026-12-11 — Task02 implementation addendum

Owner explicitly selected Task02. The Git isolation blocker is resolved in an independent
local repository at `.local/availability-implementation`, feature branch
`feature/remove-availability-restructure-matching`. Its starting HEAD and tree were verified
as exact GitHub main1d765fadd82d06d62ab3e3d55de12b42264b5485. Original root .git/worktree is unchanged.

Newly confirmed execution coupling: remove comparison-week metadata and the fifth explanation
member together across scorer values/callers, recommendation and invitation API DTOs, and
Match snapshot writer/reader. SafeMatchingProfile must stop parsing legacy schedule JSON in
Task02 so corrupt unused data cannot block scoring. Further caller tracing found that SafeInvitationProfile also validated schedules before
current invitation compatibility. Remove its schedule field/query/validation in Task02 as well;
only own-profile schedule transport is retained until Task04. This is a staged incompatible API transition;
frontend cleanup and existing snapshot migration still gate release. No legacy-data rewrite
or migration is performed in Task02. The snapshot conversion arithmetic remains a Task05 gate;
it will be specified with bounded rational reconstruction and malformed-data rejection.

# Availability removal — impact assessment

Date: 2026-12-10 (Asia/Saigon). Task: AVAILABILITY-REMOVAL-001 / user Task 01.
Status: assessment complete; implementation and release have not started.

## 1. Scope, evidence and limits

This is the design and dependency review requested before Task 02. No application code,
configuration, migration, dependency, account or database data was changed. Database access
was SELECT-only, limited to catalogs and aggregate counts; no schedule, account identity,
message or profile content was exported. The supplied screenshot is consistent with the
five-signal implementation, but is not evidence of the current deployed artifact.

| Git observation | Result |
| --- | --- |
| Original checkout | `codex/pillow-security-fix`, HEAD `bf823e96b569d9b6772cb50a7a055829936915ab` |
| Worktree | Already dirty: seven tracked documentation files plus numerous untracked documents; preserved |
| Local main | `9ec31fbcf0aadfb5347bd9eba76c2f362b205904` |
| Cached origin/main | `fac9efc0975f61995d1b60f55e0f44888a9ee8b8` |
| Remote main independently read through GitHub | `1d765fadd82d06d62ab3e3d55de12b42264b5485` |
| Git CLI network check | FAILED: DNS/getaddrinfo thread error; GitHub connector read succeeded |
| Requested feature branch/worktree | BLOCKED: Git could not create `.git/refs/heads/feature/remove-availability-restructure-matching`; no branch/worktree created |

The source inventory uses cached `origin/main`, not the older checkout's runtime files.
The GitHub compare from that SHA to remote main contains three commits: chatbot UX,
chatbot transport test correction, and the router dependency patch. Matching, profiles,
database and onboarding source are unchanged between these baselines. EN/DE locale patches
only change the chatbot namespace; the Availability keys were also read at remote main.
Before implementation, obtain the exact latest main in a writable Git worktree and create
`feature/remove-availability-restructure-matching`. Do not implement on this old root branch,
reset it, stash user work, or substitute the stale cached ref for the release baseline.

Initial reading followed `SESSION_HANDOFF.md`, `implementation-plan.md`, focused REC-002
and FE-027 contracts, architecture/workflows and source. The immutable legacy archive was
not read end to end and must remain unchanged. Completed extracts are historical evidence;
this request supersedes their Availability contracts prospectively.

## 2. Current architecture and dependency map

React/TypeScript on Vercel uses Zod response contracts, TanStack Query and a credentialed
API client. FastAPI/Pydantic owns validation, authorization and compatibility scoring.
SQLAlchemy/asyncpg accesses Supabase PostgreSQL's private `app_private` schema. Alembic in
`apps/api/alembic/versions/` owns application migrations; Supabase Edge functions are not
an alternative owner of the profile schema. No generated Supabase database TypeScript
contract was found in the tracked source; frontend types are inferred from Zod schemas.

```mermaid
flowchart TD
  A["Onboarding and profile editor"] --> B["Profile API and JSONB"]
  B --> C["Safe matching projections"]
  C --> D["Scorer and explanations"]
  D --> E["Recommendations and invitations"]
  D --> F["Match snapshot on acceptance"]
  F --> G["Current Buddy reader"]
  B --> H["Semester backup and restore"]
  C --> I["Profile details and Admin views"]
  E --> I
  G --> I
```

Availability is one nullable JSONB value on a shared profile row, with `timezone` and
`slots[{weekday,start_minute,end_minute}]`. It has no separate schedule table or CRUD API.
Schema validation normalizes overnight slots and rejects invalid zones/overlap. The
onboarding preferences editor owns its toggle, detected timezone, slots, local validation,
reload state and submission payload. Profile edit reuses that editor. Keep the final
onboarding step: it also edits Activities and matching opt-in, then checks authoritative
completion. Availability is already optional and is not one of the five completion fields.
Settings has no independent Weekly Free Time implementation. The own-profile page does
not render a schedule; its privacy text and fixtures still refer to Availability.

The matching safe projections load and validate the schedule before scoring. Removing
only the overlap calculation would leave a dependency on invalid/stale legacy JSONB.
The recommendation profile dialog, invitation participant contracts and Current Buddy
participant projection also carry the field. Admin matching consumes the safe matching
projection; Admin fixtures therefore change even though there is no separate Admin editor.

Acceptance persists numeric explanations in `app_private.matches.score_breakdown` through
`buddy_matches.compatibility_score_snapshot`. `current_buddies._compatibility_snapshot`
requires an exact five-signal key set plus `reference_week_start`. The frontend also uses
strict exact-weight parsing shared between recommendations, invitations and My Buddy.
Simply deleting Availability or changing Major's weight breaks existing saved matches.

`reference_week_start`, Monday validation and comparison-week labels exist for timezone
overlap. Their transitive references must be removed from scorer calls, API DTOs, snapshot
writer/reader and frontend; they are not ordinary chat/event timestamps.

## 3. Matching behavior: preserve signal definitions

| UI criterion | Internal key | Current weight | Requested weight | Internal calculation retained |
| --- | --- | ---: | ---: | --- |
| Interest | `interests` | 40 | 40 | Jaccard over catalog IDs and normalized custom identities |
| Activities | `activities` | 35 | 35 | Same identity-set Jaccard |
| Availability | `availability` | 15 | Removed | Remove timezone interval intersection/union and supporting code |
| Study Program | `major` | 5 | 20 | Normalized exact equality; do not add study year or semantic similarity |
| Language | `languages` | 5 | 5 | Binary shared catalog-code/custom-key overlap; proficiency does not change score |
| Total | | 100 | 100 | Fixed denominator |

New precise score: `40*I + 35*A + 20*M + 5*L`, each similarity in `[0,1]`.
Keep exact Fraction arithmetic for live scoring, half-up integer display rounding,
six-decimal public signal projection, descending precise-score ranking and profile-ID
tie breaking. Keep the weight object's nonnegative/sum-equals-100 invariant.

Missing-data policy is unchanged: no redistribution or normalization over present signals.
An empty union scores zero; one empty set also scores zero. Major missing/blank/invalid on
either side scores zero; different majors score zero. Languages have binary overlap.
Profiles admitted to recommendation scoring require at least one valid Interest and Language;
entirely missing mandatory inputs remain an eligibility failure, not permission to fabricate
an empty eligible profile. Activities and Major can be absent. Existing invitation participants
can become incomplete; their current compatibility can be unavailable. Keep that behavior.

Examples for new unit tests: all signals equal = 100; only Interests equal = 40; only
Activities equal = 35; only Major equal = 20; only Language equal = 5. Missing Activities
with all other similarities one = 65; missing Major = 80; both absent = 45. A direct helper
empty-set case scores zero, while DTO/eligibility tests separately reject missing required
Interest/Language. Test null Major, empty Activities, duplicate/custom/Unicode normalization,
symmetry, precise ranking ties and half-up boundaries. Vary legacy schedule contents and
reference dates in fixtures to prove that they cannot affect a four-signal result.

No schedule-based eligibility filter was found; schedule parsing and scoring are the actual
dependencies. Preserve active/verified USER, opposite student types, cohort, opt-in, avatar,
completion, invitation state, pagination and concurrency rules.

## 4. Frontend/backend/API change matrix

| Contract or surface | Required action | Preserve |
| --- | --- | --- |
| `GET /api/profile`, `PUT /api/profile` | Remove field from response/update DTOs, ORM and serializer | Session, CSRF, version conflicts and allowlist |
| `/api/profile/preferences` | Keep endpoint; verify editor payload after cleanup | Activities, custom values, language and Interest selections |
| `GET /api/matching/recommendations` | Four-signal explanation, schedule-free profile, remove week metadata | Bounded ranking/eligibility/privacy |
| `GET /api/matching/invitations/incoming` and `/sent` | Remove participant schedule, explanation signal and comparison week | Visibility, expiry and nullable score behavior |
| `POST /api/matching/invitations/{invitation_id}/accept` | Update scorer invocation and saved snapshot | Atomic relationship/conversation activation and locks |
| `GET /api/matching/buddies` | Four-signal snapshot/participant contract | Match IDs, conversations and access rules |
| Admin matching views | Update shared projection contracts and fixtures | Read-only/RBAC behavior |
| Onboarding preferences/profile edit | Delete slot/timezone UI, helpers/state/payload; revise labels | Activities, opt-in, authoritative finish/reload/version handling |
| Matching dialog/My Buddy | Remove schedule blocks, signal row and comparison-week labels | Other details, invitation and conversation actions |
| EN/DE | Remove feature keys; rewrite mixed labels/errors/subtitles/privacy note | Unavailable-catalog errors and unrelated service text |
| Chatbot built-in matching guide | Remove obsolete matching advice; name four criteria accurately | Historical/campus information and retrieval behavior |

`ProfileUpdate` uses `extra="forbid"`. Proposed legacy-client behavior: after removing the
declared field, old `availability` input receives 422 like other unknown fields. Do not
silently drop arbitrary fields or broaden the allowlist. Add an API test that rejects a
legacy payload without persisting its other changes. Refresh stale browser clients during
the separately approved release. Own-profile Zod objects are permissive by default, whereas
matching/invitation objects are strict; do not weaken all matching validation to hide skew.

Indirect files that a keyword search alone misses include profile client/hooks and cache
invalidation, `profile-edit-page.tsx`, `profile-page.tsx`, invitation/current-buddy parsers,
`services/buddy_matches.py`, invitation acceptance and Semester backup verification. Review
these through callers/imports even where they need tests rather than source edits.

## 5. Database findings — directly verified, read only

Production catalogs/aggregates were read on 2026-12-10; a final database timestamp was
`2026-12-10T05:30:24.319476+00:00` (12:30 Asia/Saigon). This is database evidence only,
not a fresh Render/Vercel deployment or browser verification.

| Finding | Observation |
| --- | --- |
| Alembic | `public.alembic_version = 0027_site_theme_tet` |
| Profiles | 6 total; 3 non-null Availability; all 3 non-deleted |
| Matches | 3 total; all 3 ACTIVE and all 3 snapshots contain `availability` |
| Preservation baseline | 7 users, 6 profiles, 3 matches, 3 conversations, 6 messages |
| Profile object to drop | `app_private.student_profiles.availability` JSONB |
| Check to drop | `ck_student_profiles_availability_object` |
| JSONB cleanup | `app_private.matches.score_breakdown` contains the legacy signal and reference week |
| Shared event object to retain | `app_private.events.timezone` |
| Column dependency catalog | Only the named check constraint; two dependency entries describe the same constraint |
| Availability-specific index/view/materialized view/function/policy | None found in inspected catalogs/text definitions |
| Shared RLS | Enabled, not forced, on profiles and matches; backend-access policies retained |
| Shared triggers | Profile/match Semester write barrier and Match Semester stamp; retain |

The two policies apply to `vgu_buddy_runtime`, with `USING(true)`/`WITH CHECK(true)`;
application services enforce user authorization. Inspected direct grants show profile
SELECT/INSERT/UPDATE/DELETE and match SELECT/INSERT to runtime; no returned direct grants
for anon/authenticated/PUBLIC on those tables. This does not certify every inherited-role
or provider exposure setting. Verify exact grants before/after migration without expanding
them. Foreign keys and shared indexes are not targets of this feature removal.

No dedicated Availability table, SQL scoring function or RPC was found. Tracked migration
0006 creates the column/check. Migration 0013 creates the shared JSONB score object, with
an object-type check rather than a SQL five-signal contract. Keep both historical migrations
unchanged; a new forward revision removes the objects at head. A fresh database still runs
history then removal; zero textual occurrences in migration history is not the goal.

One initial read batch incorrectly looked for Alembic in `app_private` and failed; no counts
from that failed batch were treated as evidence. The catalog lookup and subsequent successful
single-result aggregate queries established the facts above.

## 6. Proposed migration, data preservation and recovery

This section is a proposal, not executable release authorization. Do not run DDL, cleanup,
backup exports or Production writes as part of this assessment.

1. Complete Tasks 02–04 against one exact integration baseline. Remove ORM consumers before
   dropping the column: ordinary ORM loads select mapped columns even if a handler ignores them.
2. At Task 05, inspect the actual head and catalogs again; generate a new Alembic revision
   after `0027_site_theme_tet` only if that remains the head. Do not invent or reuse a revision
   ID now, rewrite 0006, use `CASCADE`, truncate profiles, or drop shared tables.
3. In isolated PostgreSQL, seed null/non-null/overnight schedules and legacy ACTIVE/ended
   snapshots. Capture private rollback data and unrelated-column/relationship fingerprints.
4. Transform saved snapshots as described below; validate all rows before committing.
   Drop the named profile check and Availability column only after dependencies are verified.
   Leave all other profile columns, preferences and relationships intact. New snapshots contain
   exactly four signals; remove Availability-only reference-week metadata.
5. Assert unchanged user/profile/Match/conversation/message identities and row counts, unchanged
   unrelated columns and RLS/grants/triggers/FKs, four weights summing to 100, score/breakdown
   consistency, and successful new/legacy relationship reads. Include soft-deleted/ended rows
   in cleanup, not only visible ACTIVE rows. Repeat on an isolated staging environment before
   any separately approved Production operation.
6. Production preflight must refresh aggregate counts, verify catalog drift, obtain a verified
   encrypted backup/snapshot and recovery manifest outside Git, and establish a restore owner.
   Existing historical backup waivers are not authorization for this destructive change.

### Existing saved Match scores

Recommended design: preserve the four saved similarities from acceptance time; remove the
Availability entry, change Major weight to 20, recompute all four weighted points and total,
and remove the schedule comparison week. Do not use current profile values to rewrite what
was compatible at acceptance. Relationship state, participants, activation time and chat are
unchanged. The displayed numeric compatibility can change; explain that in release notes.

Stored similarities are six-decimal public projections, not the original Fractions. Task 02
must define and test deterministic migration arithmetic, including half-point boundaries.
For legacy Jaccard values, reconstruct the unique bounded rational if possible (at most 40
union identities for two bounded 20-item sets), verify its six-decimal projection, and abort
on ambiguity or malformed data. Language/Major must be binary. Do not blindly multiply a
rounded float or silently round an inconsistent snapshot. Preserve original score/breakdown
in the private recovery snapshot; no permanent live legacy adapter or backup table should
remain a runtime Availability dependency after cleanup. The conversion algorithm is a gate
for Task 05, not a claim that all current snapshots have already passed validation.

Alternative of retaining five-signal snapshots indefinitely conflicts with complete removal.
Alternative of recomputing from present-day profiles changes unrelated historical semantics.
If saved data cannot be safely converted, stop and report the exact sanitized failure before
Task 05; do not delete relationships or fabricate a zero compatibility score.

### Rollback is two operations

A schema downgrade can recreate a nullable JSONB column and check; it cannot recover deleted
schedules or old five-signal scores. Data recovery requires the protected pre-migration
snapshot keyed to existing identities. Restore original schedules/scores only under approved
recovery, re-add the old snapshot week and five-signal schema as a coordinated code rollback,
and preserve later unrelated writes. A whole-database restore can lose post-release writes;
prefer a tested targeted restoration where possible. Dropping the column is irreversible
without saved data and requires explicit Production confirmation after local/staging proof.

Semester database backup derives export columns from `Base.metadata`, stores them in its
manifest, and validates the required Alembic head. An old manifest includes the removed
column. Keep incompatible-head restore blocked; do not bypass the guard or rewrite retained
backups. Test new-head backup/restore and controlled old-head recovery in isolation. Historical
backup retention is separate from active schema removal; it must not become a new live reader.

## 7. Classification rules and non-targets

REMOVE means feature declarations/calculations/UI/payload fields inside a shared file, not
delete the entire file. MODIFY means adjust contracts, callers, tests, labels or documentation.
KEEP means unrelated capability/security/history. The appendix inventories every matching
tracked file and line number for the search boundary; mixed files follow these explicit rules.

Keep Event timezone/date validation, chat/auth UTC timestamps, Semester timestamps and date
formatting outside the schedule comparison UI. Keep catalog activity removal/error handling,
navigation delivery availability, language availability, service uptime/error wording,
accommodation/room availability, sports/library availability and historical laundry/food text.
Keep audit-log redaction of `availability`/`schedule`: these are defensive denylist entries
that protect old or malicious input, not processing of the removed feature. Keep tests proving
such redaction. Keep completed task extracts, dated operations/audit reports and legacy archive
immutable; Task 07 adds prospective corrections and links instead of erasing history.

## 8. Sequential task graph and execution contracts

```mermaid
flowchart TD
  T1["01 Impact assessment"] --> T2["02 Matching engine"]
  T2 --> T3["03 Frontend"]
  T3 --> T4["04 Backend and API"]
  T4 --> T5["05 Local and staging migration"]
  T5 --> T6["06 Regression audit"]
  T6 --> T7["07 Documentation and final review"]
  T7 --> R["Separate release approval"]
  R --> P["Backup and approved Production migration"]
```

| Task | Objective and implementation | Tests / acceptance | Result now |
| --- | --- | --- | --- |
| 01 | Inspect baseline, code, docs and live catalogs; write this assessment | Classified inventory, dependency map, preservation/recovery proposal and risks | DONE — assessment only |
| 02 | Four-signal scorer/value objects; update minimal explanation construction and scorer callers; design snapshot conversion | Exact weights, missing data, unchanged signal formulas, rounding/ranking and old snapshot conversion fixtures | NOT STARTED — review boundary |
| 03 | Remove editor/schedule details/week UI, Zod/types/payloads and EN/DE keys | Onboarding/edit/reload/version/opt-in/Activities; strict four-signal parsing; desktop/tablet/mobile EN/DE | NOT STARTED; depends on 02 |
| 04 | Remove schedule schemas/exports, projections and serialization; synchronize remaining callers/API docs | Legacy-field 422, privacy, profile CRUD, invitations/current Buddy/Admin read contracts | NOT STARTED; depends on 03 |
| 05 | New Alembic revision, snapshot conversion and safe column/check removal in isolation | Upgrade/downgrade/data recovery, unchanged shared rows/FKs/RLS/grants, new-head backup and old-head guard | NOT STARTED; depends on 04 and recovery design |
| 06 | Full focused and cross-feature regression with migrated fixtures | Matching plus auth/profile/invitation/accept/chat/Event/Admin flows; PostgreSQL security and browser layouts | NOT RUN; depends on 05 |
| 07 | Update current architecture/API/database/user-flow/knowledge docs and final report | Inventory re-scan with approved history/security exceptions; task coverage/links and evidence reconciliation | NOT STARTED; depends on 06 |

Use the seven requested commit subjects in order. Each task gets an objective, implementation,
tests, acceptance and result record, and a user-facing result before continuing. Some scorer
callers and explanation schemas must change together in Task 02 to remain type-correct; final
schedule transport removal stays in Tasks 03–04. Record that overlap in the assessment if the
implementation exposes further coupling. Intermediate commits are review units, not individually
deployable releases: strict frontend weights, old backend responses and persisted old snapshots
are incompatible. Do not claim a full green build at every intermediate stage if contracts are
deliberately still being transitioned; record any such failure explicitly and close it before 06.

Release proposal: coordinated, approved write pause/maintenance, verified backup, migration,
matching API and frontend switch to the final compatible artifact, then read-only smoke and
reopening. Strict clients make an ordinary uncoordinated rolling release unsafe. Exact release
mechanism, downtime and old-client refresh are decisions for release review. No push, merge,
deploy, provider change, live backup export or destructive Production migration is authorized now.

## 9. Risk assessment

| Risk | Severity | Control |
| --- | --- | --- |
| Existing My Buddy snapshots rejected | Critical | Convert all saved snapshots; writer/reader/frontend tests |
| Schedule loss on DROP | High | Verified protected backup and tested targeted recovery; separate approval |
| Old ORM/backend runs after DROP | High | Finish consumer removal and coordinate release |
| Frontend/backend weight or strict-key skew | High | Matched artifacts, API contract fixtures, maintenance plan |
| Six-decimal snapshot rounding alters integer score | High | Bounded rational reconstruction, boundary fixtures, abort on ambiguous data |
| Old Semester backups no longer load | High | Keep head guard, prove old-head recovery and new-head round trip |
| Removing opt-in/Activities with shared form | High | Retain step and two-mutation version handling; journey tests |
| Keyword deletion removes Event timezone or security redaction | High | Classified exceptions and explicit unchanged-feature tests |
| Stale/dirty checkout loses unrelated work | High | Exact baseline verification, isolated feature branch, no stash/reset |
| Production data/catalog drift after this assessment | Medium | Repeat preflight for migration; current counts are dated observations |
| Historical text mistaken for runtime residue | Low | Retain dated records; distinguish live dependency scan from history |

## 10. Verification and decision boundary

PASS: baseline/remote comparison, source tracing, tracked reference inventory and classification,
read-only Production column/dependency/RLS/aggregate inspection, and migration/recovery design.
BLOCKED: feature branch/worktree creation due to filesystem restrictions on `.git`; CLI remote
fetch also unavailable. GitHub read-only access supplied current remote evidence.
UNVERIFIED: actual snapshot content validity/convertibility, backup/recovery readiness, staging
migration, new scorer, API regression, browser layouts and any deployed Availability removal.
NOT RUN: application suites/builds; no code change was made and these are Tasks 02–06 gates.

Task 01 is complete as an assessment, with Git isolation blocked and future execution gates
explicit. It is not a removal PASS or release GO. Stop here for the requested review before
Task 02. Do not create the final removal report or mark the overall definition of done complete.

## Appendix A. Reproducible reference inventory

Search used `git grep` because `rg` is unavailable in this environment. Scope: all tracked
text at cached origin/main, excluding immutable `implementation_plan_vgu_buddy.md` and lockfiles.
Pattern: `availability|weekly free time|weekly free|time.?slots|start_minute|end_minute|reference_week|referenceWeek`.
Related timezone/UI labels, importer/caller paths and backup schema coupling were inspected
separately. Historical archives, other worktrees, generated build outputs and private local
configuration are not alternate runtime baselines. Line numbers below refer to the cached
origin/main source; remote-main chatbot locale edits shift later line numbers.

Inventory: **129 tracked files / 544 matching source lines**; this is a reference count, not a count of files to delete.

| File | Matching lines | Classification |
| --- | --- | --- |
| `README.md` | 11 | KEEP — unrelated wording or security redaction |
| `apps/api/alembic/versions/0006_profile_catalogs.py` | 188, 238, 239 | KEEP historical migration; add new forward removal revision |
| `apps/api/app/api/matching.py` | 67, 130, 211, 249 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/main.py` | 139 | KEEP — unrelated wording or security redaction |
| `apps/api/app/models/profile.py` | 75, 76, 111 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/schemas/__init__.py` | 53, 54, 154, 155 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/schemas/matching.py` | 20, 101, 121, 146, 222, 235, 292, 305 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/schemas/profile.py` | 27, 33, 34, 38, 39, 43, 44, 46, 51, 53, 54, 57, 59, 61, 62, 66, 67, 72, 74, 79, 80, 85, 92, 96, 101, 155, 219 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/services/__init__.py` | 205, 419 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/services/audit_logs.py` | 58 | KEEP — unrelated wording or security redaction |
| `apps/api/app/services/buddy_matches.py` | 79 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/services/chatbot/data/accommodation.json` | 22 | KEEP — unrelated wording or security redaction |
| `apps/api/app/services/chatbot/data/buddyweb-guide.json` | 124 | MODIFY current matching FAQ answer |
| `apps/api/app/services/chatbot/data/campus-services.json` | 19 | KEEP — unrelated wording or security redaction |
| `apps/api/app/services/chatbot/data/historical-references.json` | 25, 64 | KEEP — unrelated wording or security redaction |
| `apps/api/app/services/chatbot/knowledge.py` | 16 | KEEP — unrelated wording or security redaction |
| `apps/api/app/services/chatbot/service.py` | 275 | KEEP — unrelated wording or security redaction |
| `apps/api/app/services/current_buddies.py` | 38, 42, 154, 155, 158, 164, 166, 208, 216 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/services/invitation_acceptance.py` | 36, 246 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/services/invitation_reads.py` | 46, 96, 97, 232, 419, 433, 434, 435, 447, 469, 479, 504, 516, 521, 537, 555, 575, 586, 591, 607, 625, 644 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/services/matching_eligibility.py` | 39, 357, 358, 359, 381 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/services/matching_recommendations.py` | 47, 48, 74, 87, 94, 115, 139 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/services/matching_scoring.py` | 16, 37, 45, 77, 89, 95, 103, 181, 187, 196, 197, 199, 201, 203, 205, 207, 211, 213, 254, 255, 256, 257, 259, 260, 307, 310, 328, 329, 330, 331, 332, 334, 350, 358, 368 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/app/services/profiles.py` | 15, 40, 144, 155, 156 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/api/tests/test_admin_matching.py` | 231 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_admin_matching_api.py` | 123 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_admin_user_api.py` | 173, 305 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_admin_users.py` | 84, 147 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_buddy_match_migration_live.py` | 59, 63, 222, 225 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_buddy_match_model.py` | 59 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_buddy_matches.py` | 56, 65, 69, 149 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_current_buddies.py` | 106, 112, 115, 230, 274 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_current_buddies_api.py` | 87, 114, 124, 177, 322 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_invitation_acceptance_live.py` | 53, 358, 367 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_invitation_mutations_live.py` | 63, 540, 549, 558, 567, 683 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_invitation_read_api.py` | 45, 122, 130, 154, 175, 217, 218, 237, 262 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_invitation_reads.py` | 34, 118, 309, 364, 398, 408, 410, 411, 412, 417, 420, 431 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_invitation_reads_live.py` | 35, 280, 289, 318 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_invitation_sending_live.py` | 231 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_matching_eligibility.py` | 123, 136, 315, 317, 395, 396, 397 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_matching_recommendations.py` | 29, 33, 77, 149, 156, 159, 164, 205, 236, 256, 263, 264, 265, 286, 292, 293, 296 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_matching_recommendations_api.py` | 42, 112, 133, 155, 183, 184, 201, 217 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_matching_schemas.py` | 17, 59, 62, 85 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_matching_scoring.py` | 19, 28, 68, 72, 73, 74, 75, 81, 82, 96, 112, 128, 135, 143, 165, 177, 185, 190, 196, 203, 212, 221, 253, 301, 305, 310, 313, 314, 316, 317, 318, 319, 350, 393, 396, 435 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_profile_api.py` | 149 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_profile_models.py` | 66, 114, 124, 132 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_profile_schemas.py` | 10, 80, 81, 85, 86, 91, 92, 93, 94, 98, 100, 102, 105, 109, 113, 114 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_profile_type_lock_live.py` | 65, 69 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_profiles.py` | 231, 251, 253, 261, 264, 265 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/api/tests/test_semester_database_backup_live.py` | 182 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/README.md` | 567 | KEEP — unrelated wording or security redaction |
| `apps/web/src/components/layout/footer.test.tsx` | 80 | KEEP — unrelated wording or security redaction |
| `apps/web/src/components/layout/user-sidebar-navigation-integration.test.tsx` | 95 | KEEP — unrelated wording or security redaction |
| `apps/web/src/features/admin-matching/admin-matching.test.ts` | 43 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/features/chatbot/chatbot-widget.test.tsx` | 413, 429 | KEEP — unrelated wording or security redaction |
| `apps/web/src/features/matching/current-buddies-section.tsx` | 30, 101, 102 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/web/src/features/matching/current-buddy.ts` | 24 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/web/src/features/matching/invitation.ts` | 7, 47, 83 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/web/src/features/matching/matching-profile-details.tsx` | 8, 17, 100, 107, 109, 110, 114, 118, 120, 121, 122, 124, 125, 177, 186 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/web/src/features/matching/recommendation.test.ts` | 40 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/features/matching/recommendation.ts` | 37, 40, 41, 44, 46, 49, 74, 90, 99, 131, 147, 170, 175 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/web/src/features/profile/profile.ts` | 9, 11, 12, 15, 17, 37, 49, 50, 66, 87, 88 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/web/src/locales/de/common.json` | 884, 885, 886, 887, 1263, 1264, 1266, 1281, 1288, 1314 | REMOVE feature keys / MODIFY mixed copy / KEEP unrelated keys |
| `apps/web/src/locales/en/common.json` | 881, 884, 885, 886, 887, 919, 928, 929, 931, 947, 1090, 1211, 1263, 1264, 1266, 1281, 1288, 1314 | REMOVE feature keys / MODIFY mixed copy / KEEP unrelated keys |
| `apps/web/src/pages/admin/admin-matching-page.test.tsx` | 55 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/pages/admin/admin-user-detail-page.test.tsx` | 80 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/pages/user/matching-page-invitations.test.tsx` | 230 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/pages/user/matching-page.test.tsx` | 75, 243, 254 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/pages/user/matching-page.tsx` | 41, 292, 293 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/web/src/pages/user/my-buddy-current-buddies.test.tsx` | 92 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/pages/user/onboarding-preferences-page.test.tsx` | 42, 132, 192, 206, 219, 254, 256, 272, 283, 317, 352 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/pages/user/onboarding-preferences-page.tsx` | 29, 47, 106, 108, 109, 110, 159, 165, 198, 202, 206, 217, 220, 222, 223, 281, 282, 283, 321, 323, 329, 334, 339, 342, 347, 377, 383, 402, 408, 409, 413, 416, 425, 431, 432, 436, 439 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/web/src/pages/user/profile-edit-page.test.tsx` | 42 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/pages/user/profile-page.test.tsx` | 50, 52 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/routes/user-routes.ts` | 57 | REMOVE feature members / MODIFY shared contracts and callers |
| `apps/web/src/test/current-buddies.ts` | 18, 22 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/test/invitations.ts` | 19, 49, 82 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/test/profile.ts` | 17, 19 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `apps/web/src/test/recommendations.ts` | 40, 42, 49, 61 | MODIFY affected fixtures/assertions; retain unrelated regression cases |
| `docs/feature-implementation-plan-audit.md` | 32, 35, 114 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/production-status.md` | 70, 218 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/ADMIN-V2-002.md` | 23 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/AUTH-019.md` | 36 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/BE-011.md` | 35, 41 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/BE-012.md` | 61 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/BE-013.md` | 32 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/BE-016.md` | 57 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/BUDDY-002.md` | 23 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/BUDDY-003.md` | 22, 44 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/BUDDY-MATCH-SENT-001.md` | 54, 58, 94, 99, 111 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/EMAIL-005.md` | 31 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/FE-026.md` | 54 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/FE-027.md` | 16, 22, 26, 31, 38, 54, 58, 59 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/FE-029.md` | 30 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/FE-033.md` | 34 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/FE-039.md` | 46, 56 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/FE-EXPLORE-WIDE-CARDS-001.md` | 23 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/FE-LANDING-FOOTER-001.md` | 8, 26 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/FE-LANDING-RESOURCES-001.md` | 16 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/FE-UI-RELEASE-001.md` | 16 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/INV-004.md` | 43 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/MATCH-003.md` | 27 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/MATCH-009.md` | 27 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/OPS-002.md` | 28 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/REC-001.md` | 31 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/REC-002.md` | 21, 33 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/REC-003.md` | 45 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/REC-004.md` | 20, 23, 30, 54 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/tasks/SEC-DEV-MINIMATCH-001.md` | 8 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/implementation/validation.md` | 261, 917, 962 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/operations/account-delete-001-production-2026-10-17.md` | 34 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/operations/supabase-maintenance-worker.md` | 101 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/ARCHITECTURE.md` | 32 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/WORKFLOWS.md` | 44, 97, 102, 104 | MODIFY current teaching/workflow guidance in Task 07 |
| `docs/project-knowledge/chatbot/HISTORICAL_SOURCE_2026-10-24.md` | 39 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/chatbot/PHASE_3_3.md` | 252 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/chatbot/PHASE_3_6_RUNBOOK.md` | 106 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/chatbot/PROVIDERS_2026-10-23.md` | 19, 30, 39, 71 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/chatbot/README.md` | 114 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/chatbot/REFINEMENT_2026-10-24.md` | 43 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/chatbot/SOURCE_AUDIT.md` | 17, 18 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/frontend/CHRISTMAS_REDESIGN_2026-11-08.md` | 78 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/frontend/EVENT_MERCH_REFINEMENT_2026-11-03.md` | 19 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/frontend/EVENT_RECAP_PRE_RELEASE_2026-11-04.md` | 219 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/frontend/EVENT_RECAP_ROLLING9_2026-11-04.md` | 109 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/frontend/README.md` | 144 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/frontend/UI_PRE_RELEASE_2026-10-31.md` | 77 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/frontend/UI_RELEASE_SECURITY_FINDINGS_2026-10-31.md` | 79 | KEEP dated history/unrelated wording; add prospective correction where needed |
| `docs/project-knowledge/learning/INTERVIEW_GUIDE.md` | 32 | MODIFY current teaching/workflow guidance in Task 07 |

Additional indirect review paths (not all contain search tokens):

| Path | Action |
| --- | --- |
| `apps/web/src/pages/user/profile-edit-page.tsx` | MODIFY labels if needed; verify reused editor |
| `apps/web/src/pages/user/profile-page.tsx` | Verify remaining display and revised privacy copy |
| `apps/web/src/pages/user/settings-page.tsx` | KEEP; no independent Availability setting found |
| `apps/web/src/features/profile/profile-client.ts` | Keep transport; verify schedule-free payload and response |
| `apps/web/src/features/profile/queries/use-own-profile.ts` | Preserve cache/version coordination; verify changed DTOs |
| `apps/web/src/features/admin-matching/admin-matching.ts` | Verify imported shared profile contract |
| `apps/api/app/api/profile.py` | Verify response model construction and legacy-field 422 |
| `apps/api/app/services/profile_completion.py` | KEEP completion rules; regression only |
| `apps/api/app/services/semester_database_backup.py` | Verify new ORM-derived columns and recovery round trip |
| `apps/api/app/services/semester_backup_verification.py` | KEEP incompatible-head guard and test it |
| `apps/api/app/models/buddy_match.py` | KEEP shared Match model/constraints; verify JSONB migration |
| `apps/api/alembic/versions/0013_active_match_persistence.py` | KEEP historical shared table/object check |
| `apps/api/alembic/versions/0007_event_tables.py` | KEEP Event timezone and dates |
| `docs/project-knowledge/ARCHITECTURE.md` | Add current removal/schema note in Task 07; keep unrelated UI-availability wording |

Existing untracked root documentation was searched separately. These matching files are
pre-existing historical/security/operations evidence and are KEEP; none is a new runtime dependency:

- `docs/implementation/tasks/EVENT-RECAP-ROLLING9-001.md`
- `docs/implementation/tasks/FE-UI-RELEASE-001.md`
- `docs/implementation/tasks/HOTFIX-PILLOW-GATES-001.md`
- `docs/implementation/tasks/HOTFIX-PILLOW-RC-001.md`
- `docs/implementation/tasks/SEC-DEV-MINIMATCH-001.md`
- `docs/operations/events-recap-backup-recipient-preflight-2026-11-04.md`
- `docs/operations/events-recap-expedited-release-2026-11-04.md`
- `docs/operations/events-recap-restore-vm-preflight-2026-11-04.md`
- `docs/operations/events-recap-rolling9-drive-verified-2026-11-04.md`
- `docs/operations/events-recap-rolling9-gate-a-2026-11-04.md`
- `docs/operations/events-recap-rolling9-hosted-ci-2026-11-04.md`
- `docs/operations/events-recap-simplified-backup-2026-11-04.md`
- `docs/project-knowledge/frontend/UI_HOSTED_VERIFICATION_2026-10-31.md`
- `docs/project-knowledge/frontend/UI_PRE_RELEASE_2026-10-31.md`
- `docs/project-knowledge/frontend/UI_RELEASE_SECURITY_FINDINGS_2026-10-31.md`
- `docs/project-knowledge/security/PILLOW_HOTFIX_GATES_2026-10-29.md`
- `docs/project-knowledge/security/PILLOW_HOTFIX_RC_2026-10-29.md`
- `docs/project-knowledge/security/PILLOW_PRODUCTION_RELEASE_2026-10-29.md`
- `docs/project-knowledge/security/RENDER_PILLOW_EXPOSURE_2026-10-29.md`
