# Availability removal release preflight - 2026-12-12

Status: IN PROGRESS. The owner authorized preflight, critical advisory remediation and deployment.
No Production mutation or release success is claimed by this preparation record.

## Published candidate and hosted verification

Feature branch: `feature/remove-availability-restructure-matching`.
Published candidate `ef568c774ee1144767e01027ccb1eec9aa208454` has exactly the same Git tree as
local source `735ea1d21570819eb037c5b076caa180bf37eb12`. All nine commit trees were compared.
[CI run 201](https://github.com/dat1507/buddyWebVer2/actions/runs/48964199789) succeeded:
frontend 1001 tests / 102 files; backend 1993 passed, 40 skipped and 13 warnings. Runtime audits
reported zero findings. This supersedes earlier records saying feature publication is pending.

## Critical development-tool advisory

The full npm audit identified `cross-spawn@7.0.6`, a development-only transitive dependency of
`eslint@9.39.5`. The critical advisory affects Windows command execution when untrusted arguments
reach batch files. The package is absent from production dependencies. This limits exposure in
the browser bundle and Linux deployment, but does not make Windows development use safe.

- [Maintainer critical advisory](https://github.com/moxystudio/node-cross-spawn/security/advisories/GHSA-ghv9-86vm-4v8m)
- [Maintainer follow-up advisory](https://github.com/moxystudio/node-cross-spawn/security/advisories/GHSA-w3gc-668g-rf8f)
- [Selected maintained patch release 7.1.2](https://github.com/moxystudio/node-cross-spawn/releases/tag/v7.1.2)

The candidate lockfile changes only the version, tarball URL and integrity for cross-spawn to
7.1.2, within the existing dependency range. Every other lock entry and package manifest is
preserved. CI now also audits all dependencies at the high threshold, retaining the existing
production-only audit. Fresh install, lint, typing, build, advisory recheck and hosted CI must
pass for the patched candidate before promotion.

Fresh npm ci installed 437 packages successfully. Local ESLint, TypeScript and production build
passed with the patched package. The resulting version is 7.1.2 (newer than the minimum 7.1.1).

The seven moderate npm entries share the development-only typescript-eslint/minimatch dependency
chain. The two underlying minimatch advisories concern pattern amplification and escaping:
[GHSA-g3hv-75wg-m249](https://github.com/advisories/GHSA-g3hv-75wg-m249) and
[GHSA-c859-jr93-m5j4](https://github.com/advisories/GHSA-c859-jr93-m5j4).
They are not seven independent runtime flaws. The application does not use this tooling to process
web requests; lint configuration and repository paths remain trusted build inputs. These moderate
findings are retained as tooling maintenance debt, not described as fixed or as a clean full audit.

## Read-only environment preflight

Remote main, Render live backend and Vercel current Production source were all `1d765fa`.
Render Production auto-deploy is OFF. Vercel main promotion triggers frontend deployment, so do
not move main until the database/backend/frontend transition is executable and its gates pass.

Production database: PostgreSQL 17.11, Alembic `0027_site_theme_tet`, six student profiles,
three non-null Availability values and three legacy Match snapshots; no null Match snapshot.
The Availability column is JSONB. The Supabase Free project has no scheduled backups.
No user identifiers, schedules, profile data, scores, credentials or private payloads are recorded.

Catalog checks found exactly the expected column and check, zero unexpected column dependencies,
and valid legacy key sets for all three snapshots. Both affected tables retain RLS. The Supabase
critical security/performance/health issue check completed with no issues. Runtime environment key
names were checked without retrieving secret values; the migration-owner URL is not in Render.
Exact numerical snapshot validation remains part of the online Alembic run, not a claimed result
of these schema/key-shape checks.

## Remaining rollout gates

Use the existing [migration and recovery runbook](availability-removal-recovery.md). Confirm live
snapshot validation, schema dependencies, a protected recovery option (or an explicit applicable
risk decision), a means to execute the exact online Alembic revision with the migration owner,
and a controlled window stopping old application writers. Do not substitute an improvised SQL
translation or a manual Alembic-head edit for the tested migration. Apply revision 0028 and deploy
compatible backend/frontend before reopening writes. Provider rollback alone cannot restore the
removed schedules or original scores. Record exact patched SHA/CI and deployment results separately.
