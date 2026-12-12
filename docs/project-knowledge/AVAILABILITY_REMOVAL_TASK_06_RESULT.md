## 2026-12-11 - Exact local environment verified; hosted gate open

Newer [exact validation](../operations/availability-removal-exact-validation-2026-12-11.md)
resolves the earlier local DNS/install/mismatch/advisory blockers:81 Python pins and installed
frontend packages match locks;1978 backend,1001 frontend/102 files and9 PostgreSQL PASS;both runtime
audits return0 findings. Ruff,mypy354,build,graph and Compose PASS. Original root work preserved.
Task06 remains IN PROGRESS for hosted/final release gates;branch-only CI push approval is pending.
No main/Production/real-data change. Older results below retain their original environment scope.

# Availability removal - Task06 regression result

Date:2026-12-11 (Asia/Saigon). Status:IN PROGRESS - LOCAL REGRESSION / EXACT-ENVIRONMENT GATES OPEN.
Task05 baseline:fd63bde. Existing feature branch; original root runtime/user work preserved.

## Implementation

Added `tests/test_availability_system_live.py`: head0028 PostgreSQL with runtime-role sessions,
real HTTP authentication/CSRF and profile writes, rejected obsolete payload without partial writes,
German recommendations with exact four weights, real invitation send/accept/replay, outsider denial,
EN/DE Current Buddy reads with no-store/privacy fields, acceptance-time score retained after a
profile edit, and persisted/idempotent chat send/read with outsider denial. Auth, capability,
CSRF and persistence services are not mocked. Settings/cookies/data are synthetic; no live email,
object-storage provider, browser or Redis/WebSocket acceptance is implied by this HTTP flow.

Recap negative-image cases now have explicit short diagnostic IDs. Exact malicious bytes,
traversal path,5MiB+1 payload and every assertion/timeout remain unchanged. This fixes Windows'
PYTEST_CURRENT_TEST size failure without skipping cases or using the previous diagnostic plugin.

ESLint excludes only untracked `.local/**` review artifacts. All286 initial lint errors came from
those bundles/harness; no tracked source or lint rule is excluded. Added `.mjs` LF handling matching
`.js`, so three existing review/verification scripts pass Prettier on Windows. Their normalized Git
content is unchanged. No application matching/profile/security-policy/runtime code was modified.

## Final verified evidence

| Gate | Result | Boundary |
| --- | --- | --- |
| Full non-live backend |1978/1978 PASS;0 failures/errors/skips;178.49s;13 existing deprecation warnings |Isolated Pillow13 runner, four other Python pins still differ |
| Image security |4/4 PASS;6.41s, also included in full run |Unchanged repeated-PNG-EXIF timeout and rotation/privacy checks |
| Migrated PostgreSQL17.11 |8/8 PASS;83.41s;0 skips |Pillow13;fresh synthetic databases;server stopped |
| Profile/matching/Buddy/chat HTTP |PASS,new integration |Real runtime-role DB/auth/CSRF;no provider/WebSocket/browser claim |
| Invitation send/read/accept |3 existing integration cases PASS |Current head0028;duplicate/replay/rollback/privacy/lock-race assertions retained |
| Type update vs activation |1 existing integration PASS |Serialization/type-lock invariants retained |
| Recap |2 existing integration cases PASS |Fresh/legacy-width upgrades,RLS/grants and real HTTP/image lifecycle |
| Site theme |1 existing integration PASS |Runtime-role/public/Admin boundary and audit transaction |
| Semester migration/recovery |Task05 PASS evidence retained |Actual binary-COPY/avatar/verification/full+targeted recovery;no relevant source change |
| Backend quality/build |Full Ruff PASS;strict CI mypy354 PASS with Pillow13;wheel/sdist PASS |Python3.12.10;cached remaining dependencies |
| Frontend format/lint/type/build |PASS |Cached versions;UI source unchanged |
| Full frontend |1001/1001 PASS across102 files;713.01s |Two threads;short TEMP;assertions/isolation/timeouts unchanged |
| OpenAPI/source inventory |PASS |Profile/explanation availability/week properties absent;four explanation keys only |
| Exact dependency locks |BLOCKED |Four remaining Python and11 frontend installed-version mismatches |
| Runtime audits |NOT VERIFIED |npm registry and PyPI DNS resolution fail;no advisory result |
| Hosted CI/staging/real recovery |OPEN |No push,remote mutation,release or real-data backup authorized |

Task03's owner16/16 EN/DE desktop/mobile matrix remains evidence for unchanged UI; it is not
physical-device/Safari/provider/full-backend browser acceptance. No new browser PASS is claimed.
Runtime keyword inventory contains only audit redaction and unrelated room/service/error wording;
frontend legacy references are negative tests. Event timezone and historical migrations remain intact.

## Pillow recovery and preserved earlier evidence

Initial cache had Pillow12.3 against the required13.0.0. First broad run:1975 PASS/1 FAIL/3 ERROR.
After short IDs:1977 PASS/1 FAIL/0 ERROR/0 SKIP in198.99s. Remaining failure was the unchanged
bounded EXIF child timeout. These logs remain; later evidence supersedes that environment only.

Found the prior isolated `pillow-security/pillow13` cp312-cp312-win_amd64 artifact. Verified all121
hashed in-root RECORD entries (SHA256 and size), copied it into Task06 scratch and loaded it ahead
of the old site-packages in a separate interpreter wrapper. Distribution metadata, imported PIL
version and native core confirm13.0.0. The original interpreter/dependencies are unchanged. With
that artifact,4 security tests,full backend1978 and rerun PostgreSQL8 all PASS. This is a verified
local dependency overlay, not a clean install of all committed pins or a new advisory audit.
Earlier live run on12.3 also passed8/8 in88.59s; the13.0 run is the current integration evidence.

## Remaining gates and network evidence

Initial Python inventory had81 pins and5 mismatches. Pillow is now resolved in the isolated runner.
Remaining pins:certifi2026.7.22 vs2026.10.18;filelock3.32.7 vs4.2.1;msgpack1.2.2 vs1.2.3;
setuptools84.0.0 vs84.1.0. Frontend has11 installed-version mismatches, including react-router8.3.1
vs8.5.1 and Vitest5.0.0 vs5.0.3. Some absent optional lock entries are platform-specific; absence
alone is not a Windows failure. Node24.11.0/npm11.6.2 match the CI major line, not the package locks.
`pip check` only passed for installed metadata; it does not validate candidate lock/pyproject parity.

Isolated `npm ci` and explicit-public-index/short-cache retry fail with npm exit-handler errors;
`npm audit --omit=dev --package-lock-only` reports ENOTFOUND registry.npmjs.org. Locked pip download
stops at Alembic1.20.0 with no candidate distributions in this environment. Public-index/isolated
Pillow download retries also find none; the successful artifact was already local. This does not
claim those versions are globally unavailable. No manifest/lock/security requirement was changed.

`pip_audit` initially cannot import stdlib venv in embedded Python. A separate diagnostic attempted
the existing MSYS3.12 venv source and failed on its distro-specific sysconfig._POSIX_BUILD import.
No shim/stdlib/security-tool patch was introduced; that mixed runtime is not accepted. A supported
full Python installation and advisory access are still needed. No dependency audit is marked clean.

## Runner notes and continuation

Intermediate logs/JUnit/inventories are ignored under `.local/task06`. Backend command from apps/api:
`pytest tests --ignore-glob '*_live.py' -q`, with a unique short C:/workspace temporary path. Final
run uses `.local/task06/python-runner/python.exe` and its verified Pillow13 overlay. CI quality:
`ruff check .`, `mypy app alembic tests`, `python -m build --no-isolation`. New package build contains
the same application source; tests/config changes do not alter the application wheel contents.

Frontend standard scripts cover format/lint/typecheck/build. Initial npm two-worker test attempt
was interrupted after roughly13 minutes without a summary, not counted PASS/FAIL. Direct-node
seven-case probes pass in fork11.64s and thread10.14s pools with short TEMP;discovery lists102 files.
The full retry uses direct Node,two threads,short fresh TEMP and unchanged isolation/assertions/
timeouts; completed1001/1001 PASS across102 files in713.01s. Standard hosted CI remains a separate exact-environment gate.

Live HTTP test requires fresh buddy_av006_local owned by synthetic av006_runner,loopback high port
AV006_TEST_PORT and exact SHOW data_directory matching .local/task06/pgdata. Explicit
AV006_CLUSTER_SUBDIR=task05 selects only the previous known synthetic cluster path,used after fresh
initdb probes stalled. Arbitrary hosts/paths/databases are rejected. Other selected suites retain
exact role/database guards. On the Pillow13 rerun,only the newly created Task06 databases were
renamed to preserved run-specific names before creating empty replacements; no test data was
silently reused/deleted. Server start/tests/fast stop were one harness. Partial initdb directories
were preserved and never published as services. No real personal data was accessed.

Next:use a permitted clean full-Python/Node environment with registry/advisory access,install exact
locks,rerun full backend (including unchanged EXIF regression),frontend and audits there,then
exact-candidate hosted CI/staging and required provider/browser acceptance. Keep protected real
backup/recovery ownership and coordinated rollout approval separate. Task06 remains IN PROGRESS;
Task07 not started. NOT READY TO PUBLISH. No Production/provider/remote database mutation,
push/merge/deploy or dependency downgrade occurred.

A full existing MSYS Python audit probe initially lacked pip in its subprocess environment; a
retry with the existing package path successfully bootstrapped the audit tool,then failed DNS
resolution for pypi.org/pypi/alembic/1.20.0/json. No missing audit module was stubbed and no successful
advisory result is assumed. Thus the final audit blocker is public registry DNS,not an accepted
waiver of the earlier embedded-runtime failures.
