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
| Task06 regression | Exact local validation PASS:81 Python pins/installed npm packages match locks;1978 backend,1001 frontend,9 PostgreSQL PASS;runtime audits0 findings;hosted CI still OPEN |
| Task07 reconciliation | Local documentation implemented and reconciled; final acceptance BLOCKED by Task06/exact-environment and release gates |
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

## Earlier execution blockers (superseded locally by exact validation)

The local frontend dependency cache does not reproduce the committed lockfile. Offline npm ci
failed ENOTCACHED; the online retry exited with npm's exit-handler error. No manifest/lockfile
was changed. Browser file inspection is blocked by protocol policy, and permitted HTTP loopback
is unreachable. Owner supplied the refreshed synthetic16-case matrix:16/16PASS, no overflow or obsolete text.
The earlier12/16 result remains history. Broader frontend regression completed1001PASS/102files.
These are local/operator results, not exact-lockfile CI or a physical-device/full-backend journey.

This record contains no new Production observations. Preserve the existing dated Production
status and do not interpret older backup waivers as approval for this destructive migration.

Task05 [result](AVAILABILITY_REMOVAL_TASK_05_RESULT.md) and [recovery preflight](../operations/availability-removal-recovery.md) record local evidence and remaining real-environment gates.

## Task06 local checkpoint

Task06 fixes Windows test-ID setup failures and local lint/line-ending tooling, and adds a real
runtime-role PostgreSQL/HTTP profile-to-chat journey. Full non-live backend1977 PASS/1 FAIL with
no setup errors/skips; real migrated PostgreSQL8/8 PASS; backend Ruff/mypy354/build and frontend
format/lint/type/build PASS on cached deps. Task03 browser16/16 evidence remains applicable to
unchanged UI, but is not a full real-provider/device journey. No additional browser acceptance.

The committed locks are not installed:5 backend and11 frontend installed-version mismatches.
Pillow12.3 still fails the unchanged EXIF bounded-cost security regression; minimum/lock remains13.
Registry DNS/acquisition and embedded-Python venv limitations block fresh installs/audits. No clean
audit, exact-lock CI, Task06 completion or publish readiness is inferred. Full frontend summary is
pending. [Task06 result](AVAILABILITY_REMOVAL_TASK_06_RESULT.md) records commands and limitations.

## Task06 final local regression - newer evidence

Verified existing Pillow13 artifact (121 RECORD hashes/sizes) in a separate runner resolves the
cached12.3 EXIF failure:full backend1978/1978 PASS;image security4/4 PASS included. Migrated
PostgreSQL rerun8/8 PASS;full frontend1001/1001 PASS across102 files. Full Ruff,mypy354,backend
package,frontend format/lint/type/build and generated four-signal OpenAPI PASS. Cluster stopped.
This supersedes the earlier Task06 local cached-Pillow failure and pending frontend summary only.

Task06 remains IN PROGRESS:four other Python pins and11 frontend installed versions differ from
locks;clean installation and runtime advisory audits remain blocked/unverified. No new hosted
CI/staging/provider/physical-device/browser journey or real recovery acceptance. Task07 and
separate coordinated release approval remain. NOT READY TO PUBLISH.

## Task07 local documentation and final review

The owner selected the next task. Current four-signal architecture/API/database/workflow/learning
explanations and the remaining-token inventory are reconciled in the [current contract](AVAILABILITY_REMOVAL_CURRENT_CONTRACT.md)
and [Task07 review](AVAILABILITY_REMOVAL_TASK_07_RESULT.md). This is independent documentation
preparation, not a waiver of Task06 or a new Production observation. Task07 remains IN PROGRESS.
Exact recovery data and compatibility with an intended old runtime must be verified separately;
head0027 alone does not prove old-code readability when already-converted rows exist.

No release GO. Exact dependencies/advisory audits, hosted acceptance and protected real backup/
recovery ownership remain OPEN. Request release approval only for a concrete validated candidate
and coordinated plan after those gates pass. Do not infer a calendar publish date from local tests.

## Exact-environment continuation - 2026-12-11

[New exact validation](../operations/availability-removal-exact-validation-2026-12-11.md) supersedes
prior cached-version/DNS/advisory blockers locally. All81 Python pins match;fresh npm ci has no
required mismatch. Backend1978,frontend1001/102 files and real PostgreSQL9 PASS. Both runtime
audits report0 findings,with Python JSON coverage equal to all37 runtime pins. Static/package/
graph/Compose checks pass. These are exact local results,not a hosted CI/staging or real-data GO.

Branch-only push/hosted CI permission was requested separately and is pending. No remote ref,
main,Production,data,DNS/provider/account or deployment change has occurred. Final Task07/release
review still needs hosted checks and protected real backup/recovery-runtime acceptance. Do not
publish the new reader onto unconverted Production snapshots. Earlier entries retain dated scope.
