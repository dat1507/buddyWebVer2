# Availability removal - publish readiness

Date: 2026-12-11 (Asia/Saigon). Decision: NOT READY TO PUBLISH.
Scope: the Availability removal candidate, not a fresh audit of the existing Production site.
No release action or Production mutation is authorized by a readiness request.

## Current evidence and execution order

| Gate | Current evidence / requirement |
| --- | --- |
| Task01 assessment | Complete; preservation and recovery dependencies identified |
| Task02 matching engine | Local matching verified; legacy snapshots require the verified Task05 migration before rollout |
| Task03 frontend | DONE - LOCAL FRONTEND VERIFIED;136 focused and1001 full frontend tests/static/build pass on cached dependencies; owner16/16matrixPASS |
| Task04 backend/API | DONE - LOCAL BACKEND/API VERIFIED;547 focused tests, guide9, mypy350 and Ruff PASS |
| Task05 schema and data | DONE - LOCAL MIGRATION/RECOVERY VERIFIED;85 focused tests, PostgreSQL integration1 PASS, two isolated upgrades/recoveries and actual Semester lifecycle; hosted/real-data gates open |
| Task06 regression | Not started; exact supported dependencies, backend/Pillow issue, migrated-data/API/browser/security/cross-feature checks must pass |
| Task07 reconciliation | Not started; current architecture/API/database/user flows, inventory and final evidence must agree |
| Release preflight | Exact candidate hosted CI, refreshed read-only environment evidence, verified protected backup/recovery owner, compatible rollout and rollback plan |
| Production release | Separate explicit authorization after a concrete reviewed candidate; coordinated migration/backend/frontend and bounded smoke |

Finishing Task05 locally does not make this candidate deployable. Unmigrated Match snapshots
are rejected by the four-signal reader; apply the verified conversion in the approved coordinated
rollout before reopening application access. Removing a column also requires protected recovery data;
a schema downgrade cannot recreate removed schedules or original scores.

## Meaning of ready

Report READY FOR RELEASE REVIEW only after Tasks03-07 and the exact-candidate technical gates
pass, with no unresolved critical compatibility/security/data-preservation issue. Actual publish
requires the approved maintenance/backup/migration/rollback sequence and owner authorization.
A calendar ETA cannot be verified before the outstanding database/recovery and environment gates
are resolved. Do not substitute a build-only result or a local mock for these requirements.

## Current execution blockers

The local frontend dependency cache does not reproduce the committed lockfile. Offline npm ci
failed ENOTCACHED; the online retry exited with npm's exit-handler error. No manifest/lockfile
was changed. Browser file inspection is blocked by protocol policy, and permitted HTTP loopback
is unreachable. Owner supplied the refreshed synthetic16-case matrix:16/16PASS, no overflow or obsolete text.
The earlier12/16 result remains history. Broader frontend regression completed1001PASS/102files.
These are local/operator results, not exact-lockfile CI or a physical-device/full-backend journey.

This record contains no new Production observations. Preserve the existing dated Production
status and do not interpret older backup waivers as approval for this destructive migration.

Task05 [result](AVAILABILITY_REMOVAL_TASK_05_RESULT.md) and [recovery preflight](../operations/availability-removal-recovery.md) record local evidence and remaining real-environment gates.
