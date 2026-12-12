# Availability removal - Task05 result

Date: 2026-12-11 (Asia/Saigon). Status: DONE - LOCAL MIGRATION/RECOVERY VERIFIED.

## Change

Added forward revision0028 after0027, with frozen four-signal conversion arithmetic and strict
validation. It converts every retained Match, including soft-deleted relationships, using
stored acceptance-time values. It never reads today's profile signals. Scores use exact fractions,
40/35/20/5 weights and half-up rounding; the14.5 boundary becomes15. Already-converted rows validate
idempotently. Malformed data and unexpected column dependencies abort before the first update.
The locked transaction removes only the obsolete profile check and physical availability column.
Historical migrations, relationship identities and unrelated data remain intact.

Downgrade restores schema only. Protected original schedules/scores are required for real recovery.
The [recovery/preflight record](../operations/availability-removal-recovery.md) documents coordinated
rollout, full restore, targeted restore and the boundary after new writes/lifecycle changes.

Semester restore now verifies each manifest column list against current model metadata, after its
existing migration-head guard and before COPY. Old-head/old-column packages fail closed; historical
manifests remain inspectable. Current-head synthetic Semester fixtures carry valid four-signal
snapshots. Migration-head assertions advance to0028. Historical offline foundation assertions still
run through0027; a new assertion proves0028 refuses offline destructive SQL without live validation.
No historical migration or assertion is removed, and no skip/timeout/dependency workaround is added.

## Verification

- PASS:85 tests across six focused migration/backup/restore/verification/avatar files,12.70s.
  Coverage includes bounded Jaccard projections, invalid inputs, exact rounding, idempotence,
  current reader compatibility and incompatible Semester manifests rejected before COPY.
- PASS:real PostgreSQL17.11 opt-in integration,1 scenario54.92s. Two fresh synthetic databases
  repeat upgrade, atomic malformed-data/schema-drift failures, fingerprints of all unrelated
  app_private data, RLS/grants/FKs/triggers/catalogs and allowed/denied role probes.
- PASS:new ORM profiles and actual Current Buddy reads; full native pre-migration dump/restore,
  schema-only downgrade limitation and targeted schedule/score recovery preserving a later bio.
  The actual Semester binary-COPY/private avatar/integrity/verification/restoration lifecycle runs
  between two additional fresh head0028 databases. No restore guard bypass.
- PASS:Alembic metadata check after migration in both synthetic upgrade databases; Ruff lint/format
  for8 changed Python files. Strict mypy results recorded in final validation closeout.

The initial restore comparison exposed PostgreSQL's equivalent CHECK-expression reserialization;
full-restore CHECKs now compare PostgreSQL-parsed definitions, with other catalogs exact. In-place
metadata remains exact. Windows long temporary paths caused a test-store file error; final harness
uses a fresh short C:/workspace temporary directory. No application validator/assertion weakening.
Synthetic test URLs satisfy the existing URL contract without real credentials. All databases are
fresh run-specific names under the guarded loopback task cluster; the server is stopped afterward.

## Remaining gates

This is local synthetic evidence, including a second local staging rehearsal, not hosted staging
or real-data recovery approval. Production was not read or changed. No provider, remote database,
secret, frontend, dependency, push, merge or deploy changes. Original root runtime/user work remains
preserved; implementation stays on the existing local feature branch.

Task06 must reproduce exact supported dependencies, resolve the known Pillow environment mismatch
and complete full migrated-system/API/security/browser/cross-feature regression. Task07 reconciles
current documentation and final evidence. Hosted candidate CI/staging, protected real backup/recovery
ownership and coordinated release approval remain separate gates. NOT READY TO PUBLISH.

Final type checks: CI-scope `mypy app alembic tests` is recorded in validation. Additional
`mypy app tests` PASS324 files and changed-module scope PASS147 files. An exploratory `mypy .`
checked356 files and reported two pre-existing missing annotations in unchanged
`scripts/recap_review.py` (outside CI typecheck scope); these are not attributed to this migration
or silently waived as a full-directory PASS.

The current Match enum supports ACTIVE only, so no invented ENDED lifecycle fixture was added.
Retention coverage uses soft-deleted Matches/profiles and validates all rows without a status filter.

Final CI-scope strict mypy:353 source files PASS (`mypy app alembic tests`).
