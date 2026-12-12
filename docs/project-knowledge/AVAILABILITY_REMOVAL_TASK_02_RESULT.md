# Availability removal — Task02 result

Date: 2026-12-11 (Asia/Saigon). Task: AVAILABILITY-REMOVAL-002.
Status: DONE — LOCAL MATCHING VERIFIED; broader dependency/environment gate remains open.

## Objective and implementation

The server scorer now has exactly four signals: Interests40, Activities35, Study Program
(`major`)20 and Language5. The weight invariant still rejects negative weights and totals
other than100. All schedule interval conversion/merging/intersection/union code, timezone
imports, schedule score contributions and scorer comparison-week parameters are removed.

Ten retained helper functions have identical ASTs to the exact main baseline. They preserve
catalog/custom identity rules, Jaccard, binary language overlap, normalized Major equality,
eligibility-pair checking, Fraction contributions and half-up display. Ranking still orders
by precise score descending, then profile ID. Language proficiency remains unweighted.

Missing Activities/Major receive zero without redistributing weight. With other similarities
one, their absence caps the result at65/80 respectively; both absent yields45. Missing required
Interests/Language still fails the existing profile/eligibility contract. A scoring golden fixture
now has precise335/6 and displayed56; it previously had275/6 and displayed46.

Matching projections no longer read or validate the legacy schedule, including invitation
participant projections that precede compatibility calculation. Matching DTOs, explanation
projection, recommendation/invitation callers and acceptance/snapshot writer/reader now use
the same four-signal contract. Comparison-week transport was removed because it only served
schedule scoring. This coupling was added to the assessment before these source edits.

New Match snapshots contain only four numeric signal objects. The reader rejects an old
five-signal snapshot; a dedicated regression documents this mandatory Task05 migration gate.
No stored Match or profile has been changed. Existing Production snapshots have not been
converted or revalidated in this task.

## Scope and Git evidence

Work is isolated in `.local/availability-implementation` on
`feature/remove-availability-restructure-matching`. Starting HEAD is exact GitHub main
`1d765fadd82d06d62ab3e3d55de12b42264b5485`, tree
`9d3e922eed348d95ff661fd41b7bae23118a3333`. GitHub confirmed main unchanged on this session.
Because original .git writes and Git CLI networking were unavailable, an independent Git
repository reads existing objects and holds hash-verified missing blobs/trees/commits.
Its baseline source and commit hashes exactly match GitHub; this is not a synthetic base.
The original branch, index, runtime source and pre-existing dirty documentation are preserved.

Task01 documentation was committed separately as `8558c1e` with the requested subject.
Task02 uses `refactor: update matching criteria and weights`. No push, merge or deployment.

Application source edits are restricted to these existing backend files:

- `app/services/matching_scoring.py`
- `app/services/matching_eligibility.py`
- `app/services/matching_recommendations.py`
- `app/services/invitation_reads.py`
- `app/services/invitation_acceptance.py`
- `app/services/buddy_matches.py`
- `app/services/current_buddies.py`
- `app/services/__init__.py`
- `app/schemas/matching.py`
- `app/api/matching.py`

Affected constructor, API and optional live-test fixtures were updated with the new contract.
Optional PostgreSQL tests were edited for future execution, not run against any database.
No frontend, dependency lock, Alembic/Supabase migration, ORM model or own-profile API/service
file changed. Schedule UI, own-profile schedule transport and database structures still exist.
Therefore Task02 completion is not complete Availability removal.

## Validation and honest limits

Focused tests exercise real scoring through ranked recommendations and current invitation
compatibility, safe projection, new snapshot serialization/reading and ASGI API transport.
They cover exact/default/invalid weights, missing/null/empty inputs, Unicode/custom identity,
language proficiency independence, exact half-up rounding, symmetry and stable ties, malformed
legacy schedule independence, privacy, authorization and pagination. They are not build-only
checks. Live PostgreSQL RLS/migration, physical browser journeys and frontend acceptance are
not part of the completed evidence.

Initial focused run:115 PASS. After the explicit legacy-snapshot rejection regression, final
counts are recorded in the closeout below. Strict mypy passed all350 app/Alembic/test files.
Focused Ruff lint/format and protected-path/AST invariants passed.

The first broad non-live backend run returned1924 PASS /9 FAIL /3 setup ERROR. Eight failures
were unchanged chatbot child-process CLI tests: the embedded interpreter did not include the
API package on its child import path. A task-local interpreter wrapper fixed that path without
changing application source; direct knowledge-status CLI then returned0 with empty stderr.
The PNG EXIF timeout was reproduced separately: the installed test environment has Pillow12.3.0,
while the committed dependency contract requires13.x. Do not interpret this failure as patched
Pillow acceptance or weaken its timeout. The three Recap setup errors did not reproduce when
that unchanged suite ran alone (3 PASS). Final broader results, including any unresolved
environment/dependency gates, must be retained below; no overall green claim is inferred.

A preliminary formatter check was invoked from the repository parent and reported unrelated
baseline formatting differences. None of those unrelated source files was formatted. Final
checks use the backend working directory/configuration and only changed files.

## Snapshot migration design carried to Task05

Keep acceptance-time similarities; do not load current profiles to rewrite history. For each
saved Interest/Activity similarity, recover `Fraction(str(value)).limit_denominator(40)` and
verify that its six-decimal public projection reproduces the saved value. The bound follows
from two schema-bounded20-identity sets. Validate finite numeric input, original retained
weights and their six-decimal points; Major and Language must be binary. Fail closed on
malformed/unrecognized data. Compute40*I+35*A+20*M+5*L exactly, use the same half-up display
rule, project the four contributions, and remove schedule/week metadata. Test the half-point
boundary and idempotent recognition of already-converted snapshots before writing migration.

Keep old snapshots/schedules only in the approved private recovery artifact. A downgrade that
recreates the column cannot recover values or original scores. Task05 still requires the
full backup, recovery owner, isolated upgrade/downgrade tests and separately authorized
Production mutation. No converter or database operation is implemented by this Task02 report.

## Release and continuation

NOT DEPLOYABLE: strict frontend parsers still expect five signals, own-profile writes still
accept Availability, and existing saved snapshots require conversion. Completing Tasks03–07
and separately approving release remain mandatory. Current four-signal source must not be
deployed alone to the existing database/frontend.

Stop after Task02 result reporting. Next is Task03 frontend cleanup after the owner's next
instruction. Preserve the feature repository and original dirty checkout.

## Final verification closeout

- PASS:223 focused matching/Admin/invitation/acceptance/API tests across18 files (9.11s).
- PASS:strict mypy350 files; Ruff lint/format29 changed Python files; git diff whitespace check.
- PASS:10 retained scorer helper ASTs unchanged; zero protected frontend/model/migration/own-profile edits.
- BROAD REGRESSION NOT GREEN:1933 PASS /1 FAIL /3 setup ERROR (138.69s); no live database tests selected.
- DIAGNOSED:all8 initial CLI failures resolved with the task-local interpreter import path.
- DIAGNOSTIC PASS:11 unchanged Recap image/commit tests, including the affected setup cases, pass
  with only long diagnostic node IDs shortened to respect Windows' environment-variable limit.
  Parameter values, assertions and tested application code are unchanged; no test was skipped.
- FAIL remains:bounded PNG EXIF regression with installed Pillow12.3.0 versus declared13.x.
  No dependency/source/timeout change was made. This prevents a full backend/release PASS claim.
- NOT RUN:PostgreSQL live/RLS/migration/recovery, frontend/browser and Production acceptance.

The full-run setup failures are retained in the record despite the isolated diagnostic PASS.
Raw JUnit and runner logs are local intermediate evidence; only synthetic test data appears.
Task02's matching acceptance passes. Overall removal/release remains incomplete and must not
be marked PASS. The dependency/environment gate must be resolved before final release audit.
