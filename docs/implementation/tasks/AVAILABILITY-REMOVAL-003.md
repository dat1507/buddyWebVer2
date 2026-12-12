# AVAILABILITY-REMOVAL-003 - Frontend cleanup

Date: 2026-12-11 (Asia/Saigon). Status: DONE - LOCAL FRONTEND VERIFIED. Owner: continue Task03.
Dependency: Task02 local commit 3e86153. Work only in the existing feature repository.

## Objective and scope
Remove the weekly schedule editor, state, validation, payload fields, frontend schemas/types,
matching schedule details and comparison-week UI. Update EN/DE copy and shared fixtures to
four signals: Interests40 / Activities35 / Study Program20 / Language5.
Keep Activities/custom preferences, opt-in, version sequencing, conflict reload, completion,
matching pagination/privacy, invitations, Buddy/chat actions and unrelated Event timezone.
No backend/database/config/dependency change, push, merge, deployment or Task04 execution.

## Acceptance and verification
Run profile/onboarding/edit/reload, recommendation/invitation/current-Buddy/Admin contract
and component tests; verify exact strict four-signal parsing and legacy-field rejection.
Run TypeScript, affected lint/format, production build and frontend regression as feasible.
Verify EN/DE desktop/tablet/mobile using synthetic local data; report unavailable gates honestly.
After completion update task/control plane/handoff/validation/index and report before Task04.

## Source and evidence

Frontend source: `apps/web/src/pages/user/onboarding-preferences-page.tsx`,
`pages/user/matching-page.tsx`, `features/profile/profile.ts`,
`features/matching/{recommendation,invitation,current-buddy,current-buddies-section,matching-profile-details}`,
EN/DE common locales, user route metadata, shared synthetic fixtures and focused tests.
Backend and database paths are unchanged.
[Detailed result and outstanding gates](../../project-knowledge/AVAILABILITY_REMOVAL_TASK_03_RESULT.md).

Acceptance remains open: dependency cache differs from lockfile, final responsive matrix
readback and final runner results must be reconciled before DONE. Task04 is not authorized.

Final automated:136 focused tests /14files and format/type/lint/build PASS on cached dependencies.
Browser final matrix/exact-lockfile/broader regression remain open. Task remains assigned.

## 2026-12-11 - Owner readback closes the responsive gate

Owner supplied the refreshed browser matrix:16/16 PASS across EN/DE, onboarding/edit and
1440/768/390/320px. Every case has overflow=false, correct=true, obsolete=false, controls=true,
and no offenders. Retain the earlier12/16 failure as history.136 focused tests and static/build
PASS are retained. Exact-lockfile reproduction/full cross-feature release regression are explicitly
carried to Task06; no exact-CI/physical-device/Safari/screenshot or Production PASS is claimed.
Task03 is locally verified. Owner already authorizes Task04 next; implementation may now start.
