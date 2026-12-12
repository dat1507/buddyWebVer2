# Availability removal recovery and rollout preflight

Date: 2026-12-11 (Asia/Saigon). Candidate revision: `0028_remove_availability`.
Status: local synthetic rehearsal verified; real staging/Production execution NOT authorized.

## Before any real-data operation

Assign a recovery operator, protected backup location, retention window and maintenance window.
Record the exact application commit, PostgreSQL version, row counts and migration head. The source
must be `0027_site_theme_tet`. Confirm the expected nullable JSONB column and named check, no
unexpected column dependencies, and validate every retained Match snapshot. A malformed snapshot
must be investigated; never delete a relationship, invent a zero or bypass validation to deploy.

While application writers/jobs are stopped, create a consistent full native PostgreSQL backup,
including ownership/ACL restoration requirements and required cluster roles. Also retain a protected
identity-keyed recovery dataset: every student profile ID and original availability, every Match ID,
original integer score and full score_breakdown. Include soft-deleted retained records. Store sensitive
values outside Git, chat, terminal output and evidence logs, encrypted with restricted access.
Verify checksums, counts, identity coverage and a restore into a separate disposable environment.
A Semester backup is not a substitute for a complete pre-migration recovery backup.

The local test uses synthetic trust-authenticated PostgreSQL and no-owner dumps. That proves the
candidate data/security contracts in that test environment; real platform ownership, cluster roles,
extensions, encryption, recovery permissions and hosted staging remain release preflight gates.
Do not reuse the local test harness against a remote database.

## Coordinated forward rollout

Keep old application writers stopped. Apply the new revision online with the approved migration
credential through the existing secret mechanism. Offline SQL export intentionally refuses this
revision: it cannot validate live snapshots. The revision sets a five-second lock wait and a
sixty-second statement timeout, locks profiles and Matches exclusively, validates schema and every
snapshot before the first rewrite, converts all retained snapshots and drops only the named check
and column in the Alembic transaction. A lock timeout or validation failure requires investigation
and a clean retry within the approved window, never removal of these guards.

Conversion uses acceptance-time signals, not current profile values. It reconstructs retained
Jaccard fractions from the stored six-decimal projection, validates old points/weights/total,
uses exact 40/35/20/5 arithmetic and half-up rounding, and removes only the obsolete signal/week.
Numeric scores may change under the new weights. Already-converted four-signal snapshots are
validated and handled idempotently. Null or inconsistent snapshots stop the operation.

Deploy the coordinated frontend/backend candidate before reopening writes. Verify head0028,
column/check absence, identity/count preservation, unrelated data/security metadata, current Buddy
reads and profile APIs. Verify matching/acceptance writes and the exact-candidate regression suite
under Task06. Record the result without exposing stored personal data. Do not deploy Task04 code
alone onto old five-signal data.

## Failure and recovery

Before transaction commit, a failed upgrade rolls back both snapshot updates and DDL/head. Keep
writers stopped and confirm the previous head/data/schema before restoring old application access.
After commit, `downgrade 0027_site_theme_tet` only recreates a nullable JSONB column and its check;
every restored schedule is NULL. It does not recover schedules or original scores. Do not restart
old code after schema downgrade alone.

Prefer a rehearsed full restore to a separate recovery database and a reviewed cutover when the
maintenance window contains no later writes. Restore the original head, schedules, scores and all
other records, then verify counts, identities, checksums and RLS/grants/FKs/triggers before cutover.
Never restore blindly over a live database. Real platform connection/cutover commands belong in
the approved environment-specific release record and must not contain credentials in arguments.

Targeted recovery is an alternative only while writers remain stopped and the original identity
sets/lifecycles are intact. In one reviewed transaction, recreate the column/check if needed, match
protected recovery rows by stable profile/Match IDs, require exact identity coverage and restore
only availability plus original score/score_breakdown. Preserve unrelated later edits. Validate
old-reader compatibility before reopening old code. New Matches created after reopening on0028
have no original legacy snapshot; missing/deleted IDs or later lifecycle changes invalidate a blind
targeted rollback. Use a forward fix or a separately reviewed recovery plan instead. Never
fabricate legacy availability points for new relationships.

## Semester packages and verification evidence

New exports use head0028 and current column metadata. Restore rejects an old required head or an
old column list before COPY. Historical packages remain inspectable; restore them only into a
separately prepared matching old-code/head recovery environment, without bypassing safety guards.

The opt-in `tests/test_availability_removal_live.py` verifies two fresh isolated database upgrades,
invalid-data/dependency rollback, all-table unrelated-data fingerprints, security catalogs and role
probes, current ORM/Buddy reads, schema-only downgrade, targeted recovery preserving a later bio,
full native backup restore and the real Semester binary-COPY/avatar/integrity/verification lifecycle.
PostgreSQL may reserialize equivalent CHECK parentheses during dump/restore; restore checks are
compared through PostgreSQL parsing, while in-place metadata is compared exactly.

Local final result: 1 integration scenario PASS in54.92s on PostgreSQL17.11; disposable cluster
stopped. Hosted staging, real backup/recovery owner, exact dependencies, Task06/07 and separate
release authorization remain open. This document grants no database or Production permission.

## 2026-12-11 - Task07 recovery-reader clarification

Source review,not new environment acceptance:0028 accepts already-four-signal snapshots at the old
head,and the isolated fixture intentionally includes one. Exact pre-migration data recovery can
therefore restore rows that an older five-signal application cannot read. Neither head0027 nor
schema downgrade proves old-code compatibility. Validate the entire protected recovery dataset
with the intended recovery runtime before real rollback;prefer a forward fix when compatible
original values do not exist. The recorded full/targeted restore proves data preservation and
new-reader compatibility after re-upgrade,not every old-runtime/mixed-snapshot combination.
[Current candidate contract](../project-knowledge/AVAILABILITY_REMOVAL_CURRENT_CONTRACT.md).
