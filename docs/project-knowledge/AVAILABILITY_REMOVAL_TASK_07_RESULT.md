## 2026-12-11 - Exact local environment verified; hosted gate open

Newer [exact validation](../operations/availability-removal-exact-validation-2026-12-11.md)
resolves the earlier local DNS/install/mismatch/advisory blockers:81 Python pins and installed
frontend packages match locks;1978 backend,1001 frontend/102 files and9 PostgreSQL PASS;both runtime
audits return0 findings. Ruff,mypy354,build,graph and Compose PASS. Original root work preserved.
Task06 remains IN PROGRESS for hosted/final release gates;branch-only CI push approval is pending.
No main/Production/real-data change. Older results below retain their original environment scope.

# Availability removal - Task07 documentation and final review

Date: 2026-12-11 (Asia/Saigon). Baseline: d90b91a.
Status: **IN PROGRESS - LOCAL DOCUMENTATION VERIFIED / FINAL ACCEPTANCE BLOCKED**.
The owner requested the next task. Documentation preparation proceeds independently; Task06's
open exact-environment gates still block final Task07 acceptance. Nothing here authorizes release.

## Reconciled documentation

The [current contract](AVAILABILITY_REMOVAL_CURRENT_CONTRACT.md) documents architecture, UI/profile
and API changes, four-signal math, eligibility, acceptance-time snapshots, physical schema
transition, Semester compatibility and recovery boundaries. Root/knowledge entry points link to
it. Workflow and interview explanations now teach 40/35/20/5, without schedule/week calculations.
The worked example is 10 +17.5 +20 +5 =52.5, displayed53; no missing-weight renormalization.
The testing guide replaces obsolete matching-timezone scenarios with missing-signal coverage.

Architecture/database baseline0022 records remain intact, with dated prospective notes identifying
local code head0028. Older deployment, audit and decision records retain their historical scope.
Current EN/DE packaged matching guidance was already correct in Task04; source is unchanged.
The API contract is documented under docs/. The apps/api README's physical-cleanup paragraph is
an intermediate Task04 boundary, superseded here by Task05 evidence; no apps/ file was edited.
Other older non-Availability product claims were not promoted into a fresh global audit.

The [inventory](AVAILABILITY_REMOVAL_FINAL_INVENTORY.md) classifies every remaining matching path
within its stated tracked-source/documentation scope. Retained terms are migration conversion/
recovery, defensive or historical tests, audit redaction, dated history or unrelated service/
room/route wording. Zero matches across the whole repository is deliberately not an acceptance
criterion: deleting those safeguards/history would be incorrect.

## Review matrix

| Area                                   | Candidate evidence                                                                                                   | Final disposition                                                            |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| Scoring/ranking                        | Exact four weights, Fraction totals, half-up display, deterministic ties and unchanged eligibility                   | Local implementation/evidence verified                                       |
| Profile/frontend/API                   | Removed controls/transport/schema; legacy PUT field rejects422; version/CSRF/ownership retained                      | Local implementation/evidence verified                                       |
| Stored Buddy state                     | Four-key writer/reader; acceptance-time score survives profile edit; chat ownership/retries intact                   | Task06 PostgreSQL/HTTP evidence retained                                     |
| Schema/data                            | 0028 frozen converter, all retained rows, fail-closed preflight, physical drop, security/unrelated-data preservation | Task05 local evidence retained                                               |
| Recovery                               | Schema-only downgrade; full/targeted exact recovery and new reader after re-upgrade                                  | Local data recovery verified; real intended recovery-runtime acceptance OPEN |
| Semester                               | New head/model columns; old-head/column manifests rejected before COPY                                               | Task05/06 evidence retained; no guard bypass                                 |
| Cross-feature                          | Event timezone, auth/UTC, audit redaction, avatars/opt-in/type locks preserved                                       | Source bytes unchanged; Task06 results retained                              |
| Backend/frontend regression            | 1978 backend,1001 frontend across102 files,8 PostgreSQL PASS; image security4 included                               | Cached/isolated local environment; not exact-lock CI                         |
| Static/build                           | Ruff, mypy354, API package, frontend format/lint/type/build and generated OpenAPI PASS                               | Task06 evidence retained; not rerun for documentation                        |
| Exact environment/audits               | Four Python and11 frontend installed versions differ; npm/PyPI DNS failures                                          | OPEN; Task06 remains IN PROGRESS                                             |
| Hosted/provider/browser/recovery owner | No new acceptance or Production evidence                                                                             | OPEN; separate release preflight required                                    |
| Task07 final review                    | Current local docs and source/evidence mapping reconciled                                                            | BLOCKED by Task06/final environment gates                                    |

## Recovery clarification

The converter and Task05 fixture allow an already-four-signal row at old head0027. Inference from
those sources: an exact old-head backup can contain a snapshot an older five-signal runtime cannot
read. Data restoration and old-code compatibility are separate claims. A new dated clarification
was appended to the [recovery record](../operations/availability-removal-recovery.md); its original
Task05 bytes remain intact. No new rollback test or real-data compatibility acceptance is claimed.
Do not invent legacy scores/schedules for new relationships to make rollback appear safe.

## Documentation validation and scope

Validation covers changed/new links, source-backed values, task-path coverage, protected-file
hashes, unchanged application/configuration/dependency bytes and whitespace. It does not claim
that every historical external URL or pre-existing knowledge-base link is healthy. No runtime
suite was repeated: Task07 changed documentation only, so the passing Task06 evidence applies.
The inventory and validation ledger record final counts and checks.

Work stays in `.local/availability-implementation` on the existing feature branch. The older dirty
original checkout keeps its runtime and user changes; root mirrors use prospective notes/focused
byte edits, with new contract source links targeting the actual feature implementation. Missing
historical pages in that older checkout are not reconstructed by copying an unrelated newer tree.

**NOT READY TO PUBLISH.** Resume Task06 with an exact-lock environment and registry/advisory access,
complete hosted and required real recovery/provider/browser gates, then perform final Task07
acceptance. An owner-approved coordinated rollout must cover protected backup, writer pause,
validated migration and matching frontend/backend release. No calendar ETA is established. No
Production, database, DNS, provider, secret, account, dependency, push, merge or deployment mutation.

## Local documentation validation - 2026-12-11

PASS: 113 matching tracked paths classified; 138 local links in the four new documents checked
in each checkout; all added feature links and targeted root candidate/source links resolve.
Task-index coverage: feature279/279; original checkout264/264, no missing/duplicate path.
All754 protected feature files and606 original-checkout files match their pre-task SHA256 bytes.
Source-backed weights/example, removed positive legacy tutorial claims, append-only recovery note,
Markdown formatting and whitespace checks PASS. Baseline unrelated broken links remain outside
this task; inherited unrelated source links absent from the feature tree retain their baseline targets,
instead of introducing invalid feature-mirror links. No claim of a global historical/external link audit.

Local documentation verification is complete. Overall task remains IN PROGRESS because Task06
exact-environment/audit/hosted prerequisites and final release acceptance are still OPEN.
