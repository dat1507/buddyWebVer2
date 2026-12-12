# Availability removal - Task04 result

Date: 2026-12-11 (Asia/Saigon). Status: DONE - LOCAL BACKEND/API VERIFIED.

## Implementation

Removed WeeklyAvailability/WeeklyAvailabilitySlot declarations and exports, timezone/overnight
normalization helpers, own-profile request/response fields, mutable-field handling and schedule
serialization. Removed the ORM column mapping and its check metadata. No physical database column,
constraint or row has changed. Historical migrations remain unchanged; Task05 owns the new forward
revision and all stored-snapshot conversion/recovery work.

ProfileUpdate keeps extra=forbid. GET/PUT/OpenAPI no longer declare the field; old null, canonical,
malformed and scalar payloads receive sanitized422 before any flush/commit, without applying name
or opt-in changes. A malformed obsolete in-memory attribute is ignored by own-profile serialization.
New regression checks confirm ORM SELECT omits the column and preserves preferences/opt-in.

Matching/Invitation/Current Buddy already transitioned in Task02. Task04 keeps their strict
four-signal contract and adjusts the retained corrupt-legacy-data test fixture to inject an
unmapped attribute rather than asking SQLAlchemy to construct a removed field. The fixture still
proves legacy content cannot affect matching. Active EN/DE chatbot guidance names40/35/20/5;
new guide tests check all four weights and absence of obsolete schedule advice. API README records
the candidate contracts and mandatory migration gate.

## Preserved behavior and non-targets

Owner/RBAC/CSRF/no-store, versions, partial updates, student-type lock, activities/custom values,
completion, profile photo transport, matching eligibility/ranking, invitations, Buddy/chat actions
are preserved. Event timezone validation, audit redaction denylist and unrelated service/room
availability wording are unchanged. Security tests and historical migration/snapshot-rejection
fixtures may still contain the removed field; they are intentional negative/history evidence.

## Verification

Initial profile/schema/service/ORM/API/eligibility selection:83 PASS. Ruff lint/format10 changed
Python files PASS after formatting one existing edited test file. Broader focused and strict mypy
results will be appended below. No live PostgreSQL, migration, backup export or Production test.

The first expanded command referenced three incorrect test filenames; it collected no tests.
The corrected command uses the actual tracked paths. This was a runner invocation correction,
not a test/code failure, skip or modified assertion. Assertions/timeouts remain intact.

## Scope and release boundary

Changes are in `.local/availability-implementation` on the existing feature branch. Original root
runtime/user work preserved. No dependencies/configuration, physical database, migration history,
Production/provider, push/merge/deploy changes. No Task05 implementation.

NOT READY TO PUBLISH. Old stored Match snapshots still require conversion, physical cleanup needs
protected recovery evidence, and exact-dependency/full cross-feature/hosted release gates remain.
Task02's installed Pillow12.3 vs declared13.x issue is not resolved by this task.

## Final verification closeout

- PASS:547 focused backend tests across29 files,88.44s. This includes profile schema/model/service/
  API, catalog/completion, scoring/eligibility/recommendations, invitation acceptance/reads,
  current Buddies, Admin, audit and chatbot source/conversation/FAQ contracts.
- PASS:final guide/metadata selection9 tests after refreshing only the matching entry's
  verified date to2026-12-11 and source titles to the local candidate, not Production/main.
- PASS:strict mypy350 source files; Ruff lint and format10 edited Python files; diff whitespace.
  The new guide test's language annotation was narrowed to Literal[en,de] after the first mypy
  report. No runtime workaround or assertion/timeout/skip change was needed.
- PASS:protected Event timezone, audit denylist, migration/Supabase/config/dependency paths
  unchanged. Remaining runtime keyword matches are defensive redaction or unrelated service,
  room and historical wording. Weekly schema and scorer-week declarations have no runtime matches.
- PASS:Task03 broader frontend regression1001 tests across102 files,706.32s, on cached dependencies.
  This includes auth/session/role guards, profile/onboarding/edit, Matching/invitations/Buddy/chat,
  Events/Recaps, Admin and shared contracts. It supersedes the earlier interrupted broad run only.
- NOT CLAIMED:exact-lockfile CI, full backend regression, migrated PostgreSQL/RLS/data recovery,
  physical mobile/Safari, hosted candidate CI or Production acceptance. Known Pillow/cache issues
  remain Task06/release gates. No database, DDL, provider, push/merge or deployment action.

Task03 and Task04 are locally verified. Task05 is the next implementation dependency, still not
started; no publish readiness is inferred. See the current release-readiness record for remaining
conditions. Original root runtime and user work remain preserved.
