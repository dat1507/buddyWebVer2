## 2026-12-11 - Exact local environment verified; hosted gate open

Newer [exact validation](../../operations/availability-removal-exact-validation-2026-12-11.md)
resolves the earlier local DNS/install/mismatch/advisory blockers:81 Python pins and installed
frontend packages match locks;1978 backend,1001 frontend/102 files and9 PostgreSQL PASS;both runtime
audits return0 findings. Ruff,mypy354,build,graph and Compose PASS. Original root work preserved.
Task06 remains IN PROGRESS for hosted/final release gates;branch-only CI push approval is pending.
No main/Production/real-data change. Older results below retain their original environment scope.

# AVAILABILITY-REMOVAL-006 - Migrated-system regression

Date:2026-12-11 (Asia/Saigon). Status:IN PROGRESS; owner assigned Task06.
Baseline:fd63bdeb6fdf2753b56010127cd2eabee6cb5632 on the existing local feature branch.

## Scope

Reproduce committed frontend/backend dependency locks in isolated local environments. Investigate
known cached Pillow12.3 versus required13.x and Windows test parameter environment-size failures.
Never downgrade dependency/security requirements, relax tests or report cached versions as exact.
Run full non-live backend regression, frontend CI checks when exact dependencies are available,
security/type/build checks, and focused migrated PostgreSQL lifecycle/API coverage for profiles,
matching, invitation acceptance, Buddy/chat, Events/Recaps and Semester compatibility. Retain prior
PASS evidence unless new changes or this full-system contract require another regression run.
Use fresh synthetic loopback databases only. Preserve historic migrations and original root work.

## Sources

- `.github/workflows/ci.yml`, `apps/api/pyproject.toml`, both requirements lockfiles,
  `apps/web/package.json`, package-lock, Vitest config and test setup.
- Task05 result/recovery record and current release-readiness record.
- Existing focused `test_*_live.py` migration/lifecycle helpers and affected API tests, only as
  selected by the regression matrix. Image processing/test modules for a reproduced Pillow failure.
- Existing frontend/backend source/tests implicated by reproducible failures. Fix only defects
  within regression scope; preserve assertion strength, security guards and timeouts.

## Acceptance and boundaries

Record exact dependency verification separately from cached diagnostics. Full selected test runs
must finish with summaries and honest skip/error counts. Prove the four-signal profile/matching/
acceptance/current-Buddy flow on migrated PostgreSQL and retain cross-feature/security coverage.
Run CI-scope Ruff/mypy/build and relevant dependency audits where the network permits. Browser
EN/DE desktop/mobile evidence remains distinct from full backend/provider/device acceptance.
Document unavailable hosted CI/staging and real protected backup/recovery gates as OPEN. No push,
merge, remote database, Production, provider configuration or deployment. No Task07 implementation.
If environment restrictions block a gate, implement all feasible checks, preserve reproductions
and leave Task06 IN PROGRESS rather than declaring release readiness.

## Final local implementation evidence

1978/1978 backend PASS (178.49s) with verified isolated Pillow13;1001/1001 frontend PASS across102
files (713.01s);8/8 real migrated PostgreSQL cases PASS (83.41s). Full Ruff,strict mypy354,
backend wheel/sdist,frontend format/lint/type/build and generated OpenAPI checks PASS. Database
server stopped. No payload/assertion/timeout/security requirement weakened. Standard hosted CI,
exact locks (four Python/11 frontend installed-version mismatches) and audit gates remain OPEN.
Task06 stays IN PROGRESS - EXACT-ENVIRONMENT GATES OPEN; do not start Task07 or publish.
[Result](../../project-knowledge/AVAILABILITY_REMOVAL_TASK_06_RESULT.md).

Pillow13 is the existing cp312 Windows artifact:121 RECORD hashes/sizes verified, copied into a
separate Task06 runner; original interpreter remains unchanged. Old Pillow12.3 failure/setup
records remain history and are superseded only by the completed local13.0 runs. No production
image-code workaround or dependency downgrade. Full clean dependency installation still required.

Focused implementation files:.gitattributes,apps/web/eslint.config.js,apps/api/tests/test_recap_images.py
and new test_availability_system_live.py. Review .mjs files required local LF normalization only;
Git-normalized content unchanged. No runtime/security-policy/migration/dependency source change.
