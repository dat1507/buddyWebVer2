# Availability removal - Task03 result

Date: 2026-12-11 (Asia/Saigon). Task: AVAILABILITY-REMOVAL-003.
Status: DONE - LOCAL FRONTEND VERIFIED; exact dependency/release regression gate carried to Task06.

## Implemented behavior

The shared onboarding/profile editor no longer contains schedule toggle, timezone/slot state,
controls, validation, reload handling or payload fields. Its final step retains Activities,
custom Activities, opt-in and authoritative profile completion. Preference changes still save
before opt-in using the returned version. Version conflict reload retains the existing flow.

Frontend own-profile schemas/types no longer declare or parse schedules. Existing permissive
own-profile unknown-field stripping remains; a malformed obsolete schedule is ignored and
not retained. Matching, invitation and current-Buddy parsers remain strict: four signals with
exact weights Interests40 / Activities35 / Study Program20 / Language5. They reject old signal,
old Major weight, missing signal, participant schedule and comparison-week metadata.

Matching details and Current Buddy remove schedule sections and comparison-week labels.
Both EN/DE remove feature keys and revise onboarding/edit/privacy/recommendation copy. Shared
fixtures and Admin/profile tests follow the new contract. The synthetic score fixture now
uses83 =30+28+20+5. Unrelated Event timezones, dates, preference validation and chat actions remain.

## Verification and limits

The initial14-file focused run had133 PASS /2 FAIL: one obsolete expected progress count and
one existing asynchronous custom-Interest remount case. The count was corrected to four
signal progress bars in the dialog (Current Buddy has an additional overall bar). The unchanged
Interest case passed on rerun. The next focused run had135 PASS /1 FAIL: the new conflict test
submitted before TanStack Query's scheduled cache notification reached the component. Flushing
that notification in the test fixed it; the full onboarding suite then passed8 tests. No product
source, assertion, retry/timeout or skip was weakened for those asynchronous test cases.

The new cross-endpoint contract suite passed25 tests. Initial TypeScript, affected ESLint and
production build passed with the cached runtime; existing chunk-size advisory remains. Final
post-responsive checks and broad regression are recorded in the continuation addendum below.

The available dependency cache does NOT reproduce the committed lockfile. Installed versions
include Vite8.2.2, Vitest5.0.0, TypeScript6.0.3, react-router8.3.1 and Zod4.5.4. The source requires,
among others, Vite8.2.4, Vitest5.0.3, react-router8.5.1 and Zod4.6.6. An isolated offline npm ci
failed ENOTCACHED for zustand5.0.15. The source manifests/lockfile and original dependencies were
not changed. These results cannot be called exact-lockfile CI or release acceptance.

## Browser evidence

The in-app browser reported no browser route. Native Brave could not connect to loopback
(ERR_CONNECTION_TIMED_OUT). A bundled file-based synthetic fixture rendered the actual editor,
MatchingProfileDetails and CompatibilityDetails. Native accessibility inspection confirmed
Activities/custom Activity input, opt-in controls, no schedule UI and four contributions with
weights40/35/20/5. Setting the custom Activity input updated the real component's character count.
Mouse input and screenshot capture failed with SendInput/GetLastError87; no screenshot PASS.

A16-case real Chromium iframe matrix covers EN/DE, onboarding/edit and1440/768/390/320px.
The first run completed16/16 with12 PASS. All cases had four expected weights, retained controls
and no obsolete feature text. German390/320 overflowed to409px in both modes; other cases did not
overflow. This is a measured failure, not a visual PASS. Compatibility contribution labels/values
now wrap, and the long localized submit button allows wrapping with a minimum touch height.
Final matrix readback remains required; no final mobile or full-journey acceptance is inferred.

Only synthetic local data was used. The iframe fixture is component/layout evidence, not a
full authenticated page, production backend or physical mobile/Safari journey.

## Scope and continuation

Implementation repository: `.local/availability-implementation`, existing branch
`feature/remove-availability-restructure-matching`, Task02 baseline3e86153. Original root runtime
and dirty work are preserved. No backend/model/API/migration/Supabase/config/dependency source
change, database/provider/Production action, push, merge or deploy. Task04 has not started.

Do not close Task03 until final focused/static checks and the corrected responsive matrix are
verified, and the dependency reproduction limitation is resolved or explicitly carried into the
final regression gate. Overall removal remains NOT DEPLOYABLE: own-profile backend cleanup and
existing snapshot migration still belong to Tasks04/05. Task02's backend/Pillow gate is retained.

## Final automated closeout

PASS:14 focused files /136 tests (138.96s); post-change Prettier, TypeScript, affected ESLint
and production build all exited0. The new strict contract cases and conflict reload are included.
The broad four-worker frontend run was interrupted after more than7 minutes without a result
summary; it is NOT a completed regression PASS. No timeout/assertion/skip or runner configuration
was changed. Final focused two-worker execution completed normally.

Outstanding: reproduce committed dependency versions; rerun the corrected16-case responsive
matrix and obtain visual/interaction acceptance; finish broader regression on that environment.
The retained first matrix is12/16 PASS and must not be relabelled as a final responsive PASS.
Task03 stays assigned and IN PROGRESS. The local development server was stopped; no test runner
is intentionally left running. Offline fixture/rebuild inputs and raw logs remain local scratch.

## 2026-12-11 - Final responsive acceptance supplied by owner

The owner refreshed the rebuilt matrix and supplied all16 records: EN/DE x onboarding/edit x
1440/768/390/320px. All16 PASS: overflow=false, correct=true, obsolete=false, controls=true,
offenders=[]. Reported scroll widths are1425/753/375/305 respectively. This verifies the wrapping
fixes in real Chromium frames and supersedes only the earlier pending matrix gate. Historical
12/16 evidence remains unchanged. Native screenshot/physical-device/Safari/full real-backend
browser acceptance is not implied. The supplied records are trusted operator evidence.

Task03 acceptance is complete locally: focused136 tests, static/build and final16-case layout
matrix. Exact dependency reproduction and final cross-feature/release regression remain explicit
Task06 gates, not Task03 claims. The ongoing broad frontend run will be recorded separately.
Task04 is now assigned under the owner's existing instruction; no publish authorization exists.

## Broader frontend regression closeout - 2026-12-11

The resumed two-worker run completed1001 PASS across102 files in706.32s, with no test config,
timeout/assertion/skip change. This replaces the interrupted-run limitation for local frontend
regression only. Cached dependency versions remain different from the committed lockfile; no
exact-environment CI or release PASS is implied. Final owner matrix16/16PASS remains accepted.
