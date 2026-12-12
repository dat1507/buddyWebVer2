# AVAILABILITY-REMOVAL-005 - Schema and saved snapshot transition

Date: 2026-12-11 (Asia/Saigon). Status: DONE - LOCAL MIGRATION/RECOVERY VERIFIED.
Dependency: Task04 local commit9b7638a; Tasks01-04 locally complete.

## Objective and authorized scope

Implement a forward Alembic revision after the verified local head0027_site_theme_tet. Convert
all retained Match score snapshots to four signals using acceptance-time similarities, without
reading current profiles. Remove only the named profile schedule check and physical column.
Exercise only fresh disposable loopback PostgreSQL databases with synthetic data; no Production,
remote database, live export, provider/secret/account, push/merge/deploy or Task06 implementation.
Production backup/recovery-owner and deployment authorization remain separately required.

## Focused sources and verification

- New `apps/api/alembic/versions/0028_remove_availability.py`: frozen pure snapshot converter,
  data-validation preflight, transactionally locked upgrade, explicit schema-only downgrade.
- Existing `current_buddies.py`, `buddy_matches.py`, `matching_scoring.py`,
  `matching_recommendations.py` and `tests/test_current_buddies.py` as contract references.
- `app/services/semester_database_backup.py`, `tests/test_semester_database_backup.py`,
  `tests/test_semester_database_backup_live.py`, related restore tests and current backup runbook.
- New focused migration arithmetic/offline/isolated PostgreSQL tests, with scoped fixtures.
- Existing migrations0006/0013/0027 and Alembic env for dependency/transaction/grant contracts.

## Acceptance

Validate finite/non-boolean numeric input, exact allowed keys/weights, projected point
consistency, binary Major/Language and recognized week metadata for legacy snapshots. Recover
unique Jaccard fractions with denominator<=40 from six-decimal similarities and use exact
40*I+35*A+20*M+5*L/half-up arithmetic. Fail closed on malformed or inconsistent data; recognize
already-converted snapshots idempotently. Never fabricate zero scores or delete relationships.

Use isolated synthetic ACTIVE/ended/deleted cases, null/non-null/overnight schedules and boundary
scores. Prove atomic failure, preserved identities/counts/unrelated columns/FKs/RLS/grants/triggers,
new/old stored snapshot read compatibility, schema downgrade limitations, full backup recovery and
targeted recovery preserving unrelated later writes. Prove new-head Semester backup/restore and
old-head/old-column manifest rejection without bypassing existing guards. Historical migrations
and completed evidence remain immutable. Record any unavailable real staging/recovery gate honestly.

## Release boundary

A downgrade recreates an empty nullable column, not original schedules/scores. Protected original
values and a tested recovery operator/plan are mandatory for real data. No automatic recovery table
or permanent runtime legacy adapter. Task05 alone is not release GO; Task06/07 and separate release
preflight/authorization remain. See the assessment and Task02 result for preserved recovery design.

Coupled head assertions: tests/test_migrations.py and tests/test_recaps_live.py advance to0028.
Semester restore target adds exact current metadata-column matching after its existing head guard,
before any COPY. Historical manifests remain inspectable; old-code recovery stays separate.

## Final local acceptance

85 focused tests and1 real PostgreSQL integration PASS; two isolated upgrades, atomic failures,
full/targeted recovery and actual new-head Semester lifecycle verified. Alembic metadata check
and Ruff8 files PASS. Real hosted staging/recovery-owner gates remain release preflight; no remote
operation was performed. [Result](../../project-knowledge/AVAILABILITY_REMOVAL_TASK_05_RESULT.md).
[Recovery](../../operations/availability-removal-recovery.md). Tasks06/07 remain.

Lifecycle clarification from source: the current Match enum supports ACTIVE only. ENDED is not a
valid fixture; retained soft-deleted Match/profile cases cover inactive retention without altering
product lifecycle or enum. All-row conversion has no status/deletion filter.

Final CI-scope strict mypy:353 source files PASS (`mypy app alembic tests`).
