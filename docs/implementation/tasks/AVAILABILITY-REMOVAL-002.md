# AVAILABILITY-REMOVAL-002 — Matching engine restructure

Owner assigned on 2026-12-11. Status: DONE — LOCAL MATCHING VERIFIED; broader regression gate open.
Dependency: completed AVAILABILITY-REMOVAL-001 assessment, reviewed by the owner through
the explicit request to continue Task 02.

## Objective and scope

Remove schedule/timezone overlap from scoring; use Interests40, Activities35, Major20,
Language5. Preserve each remaining similarity calculation, fixed missing-data denominator,
eligibility, exact Fraction scoring, half-up display and deterministic ranking.

## Implementation boundary

Use feature/remove-availability-restructure-matching in the independent local repository
`.local/availability-implementation`, starting at exact main1d765fa. Original root checkout
and its dirty work are preserved. GitHub objects were hash-verified locally because direct
Git network access and original .git writes are unavailable.

The four-signal explanation and comparison-week removal must propagate through scorer
callers, matching projections, recommendation/invitation DTOs and saved-snapshot writer/reader
in this task. This is required coupling, not completion of Tasks 03–04. Own-profile schedule transport stays for subsequent cleanup. Invitation participant
schedule removal is included because its parsing precedes current compatibility scoring. Update the impact assessment
before editing these shared contracts. No schema migration or Production action.

## Tests and acceptance

- Exact four weights and total100; invalid weights rejected.
- Golden scores, symmetry, missing/null/empty signals, Unicode/custom identities, language
  overlap and Major equality; no schedule/date input influences scoring.
- Safe projection ignores legacy stored schedules; eligibility rules unchanged.
- Ranked recommendation, invitation and acceptance/snapshot integration contracts synchronized.
- Existing database snapshots require Task05 conversion; candidate is not deployable now.
- Record PASS/FAIL/BLOCKED/UNVERIFIED explicitly; no build-only acceptance.

## Result

223 focused tests PASS; mypy350 and focused Ruff29 files PASS. Ten retained scorer helpers
are AST-identical; frontend/models/migrations/own-profile paths unchanged. Full non-live backend
run:1933 PASS /1 FAIL /3 setup ERROR. CLI import issues were resolved by a task-local runner;
11 Recap tests PASS in isolation after shortening diagnostic IDs for Windows' environment limit.
PNG EXIF remains FAIL with installed Pillow12.3.0 versus required13.x. No timeout/skip or
application dependency change. Live PostgreSQL, frontend/browser and Production are UNVERIFIED.

[Detailed result](../../project-knowledge/AVAILABILITY_REMOVAL_TASK_02_RESULT.md).
No database write, migration, push, merge or deployment. Existing snapshots still require Task05.
Task02 code is locally committed on the feature branch; report its result and stop before Task03.

Focused source paths: `apps/api/app/services/matching_scoring.py`, `matching_eligibility.py`,
`matching_recommendations.py`, `invitation_reads.py`, `invitation_acceptance.py`, `buddy_matches.py`,
`current_buddies.py`, `services/__init__.py`, `schemas/matching.py`, `api/matching.py`.
Tests include test_matching_scoring, test_matching_eligibility, test_matching_schemas,
test_matching_recommendations and its API, test_current_buddies and its API, test_buddy_matches,
test_invitation_reads and its API, Admin matching, invitation send/accept/mutation service/API.
