# Availability removal - publish readiness

Date: 2026-12-11 (Asia/Saigon). Decision: NOT READY TO PUBLISH.
Scope: the Availability removal candidate, not a fresh audit of the existing Production site.
No release action or Production mutation is authorized by a readiness request.

## Current evidence and execution order

| Gate | Current evidence / requirement |
| --- | --- |
| Task01 assessment | Complete; preservation and recovery dependencies identified |
| Task02 matching engine | Local matching verified; stored five-signal snapshots still incompatible |
| Task03 frontend | Implemented;136 focused tests/static/build pass on cached dependencies; final browser matrix and broader regression pending |
| Task04 backend/API | Owner authorized after Task03; implementation contract and focused changes prepared, not yet applied |
| Task05 schema and data | Not started; mandatory conversion of all legacy score snapshots, removal of physical schedule column/check, isolated upgrade/recovery and Semester backup compatibility |
| Task06 regression | Not started; exact supported dependencies, backend/Pillow issue, migrated-data/API/browser/security/cross-feature checks must pass |
| Task07 reconciliation | Not started; current architecture/API/database/user flows, inventory and final evidence must agree |
| Release preflight | Exact candidate hosted CI, refreshed read-only environment evidence, verified protected backup/recovery owner, compatible rollout and rollback plan |
| Production release | Separate explicit authorization after a concrete reviewed candidate; coordinated migration/backend/frontend and bounded smoke |

Finishing Task04 alone does not make this candidate deployable. Existing Match snapshots are
currently rejected by the new four-signal reader until Task05 converts them; deploying early
would break existing Buddy reads. Removing a column also requires protected recovery data;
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
is unreachable. Owner readback of the rebuilt synthetic16-case matrix has been requested.
The earlier12/16 result remains historical measured evidence; no corrected responsive PASS yet.
The broader frontend run is in progress, not a PASS until its final summary is captured.

This record contains no new Production observations. Preserve the existing dated Production
status and do not interpret older backup waivers as approval for this destructive migration.
