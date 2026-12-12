# Availability removal: exact-environment acceptance

Date: 2026-12-11 (Asia/Saigon). Runtime/test source baseline: 4ef2ad8ec07ef18cd1c3d537e110d7946ce459aa.
Status: **EXACT LOCAL TECHNICAL GATES PASS; HOSTED/RELEASE GATES OPEN**.
This dated record supersedes earlier local dependency/DNS blockers, not prior Production evidence.

## Environment and integrity

A fresh Python 3.12.10 full distribution was obtained from the Python Software Foundation NuGet
package `python`3.12.10. Archive SHA512 matches the NuGet catalog metadata; SHA256 is
`0EB85C2DFCCCCF1B17352DE4C397F69194035B7D37149EACC16F1147D93DE3B8`.
The stock stdlib includes venv/ensurepip. A new isolated venv installed all 81 requirements-dev.lock
pins from downloaded Windows wheels, then installed this project editable without dependency or
build-isolation upgrades. All81 pins match exactly; pip check PASS. No old package overlay/shim.

Node24.11.0/npm11.6.2 performed a fresh npm ci against the committed package-lock. All437 installed
package versions match; no required package missing. Other optional lock entries are platform
specific. No source manifest/lockfile/version was changed. The verified exact node_modules was
promoted into the feature checkout; the old cache remains under .local/task06-exact/previous-web-cache.
The original dirty root checkout and its dependencies were not changed.

## Verification

| Gate                           | Final result                                                                                                  |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------- |
| Full backend non-live          | 1978/1978 PASS; 0 failures/errors/skips; 138.04s; 13 existing deprecation warnings                            |
| Full frontend                  | 1001/1001 PASS across102 files; 642.94s; default isolation/timeouts, 2 workers                                |
| PostgreSQL17.11                | 9/9 PASS; 104.52s; fresh synthetic databases; server stopped                                                  |
| Data/recovery/Semester         | Includes0028 validation/atomicity, full+targeted recovery, actual Semester COPY/avatar/verification lifecycle |
| HTTP/concurrency/cross-feature | Profile/matching/acceptance/Buddy/chat, invitation races, type lock, Recap and runtime-role theme checks      |
| Backend static/package         | Full Ruff PASS; mypy354 PASS; wheel/sdist build PASS; Alembic heads/history PASS                              |
| Frontend static/build          | Format, lint, typecheck and build PASS; active promoted environment type/lint/format also PASS                |
| Docker Compose                 | Exact CI dummy environment; config --quiet exit0; no daemon/container/database started                        |
| npm runtime audit              | 0 known vulnerabilities; omit=dev; live registry response                                                     |
| Python runtime audit           | All37 runtime lock pins audited; 0 vulnerability records; 0 skipped/missing inputs                            |

Python audit used pip-audit2.10.1 strict mode, an explicit short HTTP cache and a60-second network
socket timeout. --disable-pip/--no-deps avoids repeating resolution for this fully pinned lock;
JSON package/version sets were checked equal to all 37 runtime pins, while actual dependency
consistency was separately proved by pip check and81-pin parity. No vulnerability IDs, packages or
application/security tests were ignored. The unchanged PNG EXIF child timeout still runs in the
full backend suite; the60-second setting affects advisory network reads only.

## Reproductions and qualifications

A first frontend-only snapshot omitted the shared invitation contract: 101 files/988 tests passed,
one suite failed collection. The fixture was restored by making a faithful monorepo snapshot of
1157 tracked files, each SHA256-checked at creation. The full corrected run passed all 1001 tests.
No assertion/timeout/skip/source workaround was used. Private/untracked environment files were
excluded. Frontend and shared contract hashes were rechecked against the actual feature source.

The initial default-cache Python audits produced no final result and were interrupted. A shorter
socket timeout then hit a read timeout. The final strict audit used a task-owned cache and60-second
socket timeout and completed; its JSON has exactly37 input pins and no findings/skips. A single-
package probe was diagnostic only, not counted as the complete audit. Audit results describe known
advisories returned for those versions on this date, not a guarantee that all security risks vanish.

Logs, JUnit, dependency reports, source manifests and audit JSON are ignored under .local/task06-exact.
The portable Python/venv is local tooling, not bundled into the application. All actual database
work was confined to the existing guarded loopback synthetic cluster; new databases were created,
previous Task06 synthetic databases preserved by renaming, and the cluster stopped afterward.

## Hosted CI and release boundary

Read-only remote verification found main still at1d765fadd82d06d62ab3e3d55de12b42264b5485,
an ancestor of this candidate; the feature ref was absent. A standard origin URL was configured in
the independent feature repository only. No remote ref was changed. No push CI run exists for4ef2ad8.
Branch-only push/hosted CI permission was requested separately and remains pending until the owner
answers. Never interpret elapsed waiting time as approval. No main merge or Production deploy.

Task06 local exact-environment gates are verified. Its hosted gate and final Task07/release review
remain open. Existing UI matrix evidence is retained, not advertised as a new provider/device/browser
journey. Hosted CI/staging, protected real backup and intended recovery-runtime acceptance remain
unverified. No real-data export, Production migration, DNS/provider/account mutation or release was
performed. **NOT READY TO PUBLISH** pending those explicit release gates.

Registry provenance: [Python package metadata](https://api.nuget.org/v3/registration5-gz-semver2/python/3.12.10.json)
and [NuGet archive](https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg).
Only public package metadata was queried; no application user data was sent to advisory services.
