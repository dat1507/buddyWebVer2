# AVAILABILITY-REMOVAL-004 - Backend and API removal

Date: 2026-12-11 (Asia/Saigon). Owner authorizes execution after completing Task03.
Status: DONE - LOCAL BACKEND/API VERIFIED. Task03 local acceptance is complete.

## Objective and scope

Remove weekly schedule schemas/exports, owner profile request/response fields, mutable-field
processing and ORM mapping/check metadata. Remove active guide advice about schedule scoring.
The physical database column/check and legacy Match snapshots stay untouched until Task05.
Keep strict unknown-field422, optimistic versions, CSRF, owner/RBAC/privacy, completion,
activities/custom preferences, student-type locks, invitation acceptance and Buddy/chat behavior.
Keep Event timezone handling and audit redaction denylist entries for old/malicious inputs.

## Focused source and tests

- `apps/api/app/schemas/profile.py`, `app/schemas/__init__.py`, `app/services/profiles.py`,
  `app/models/profile.py`, `app/api/profile.py` and directly coupled constructors.
- `apps/api/app/services/chatbot/data/buddyweb-guide.json`; focused guide retrieval tests.
- `apps/api/tests/test_profile_schemas.py`, `test_profile_models.py`, `test_profiles.py`,
  `test_profile_api.py`, `test_matching_eligibility.py`, matching/invitation/current-Buddy/Admin
  and directly coupled profile catalog/completion tests.
- Current backend API documentation `apps/api/README.md`; generated OpenAPI assertions.

## Acceptance

Prove legacy availability payloads (including null and malformed schedules) return sanitized422
without applying other fields; responses/OpenAPI/ORM queries no longer include the feature.
Prove profile updates/version conflict, preferences, privacy, matching and relationship API
contracts still pass. Verify Event timezone and security redaction unchanged. Run focused tests,
Ruff and strict mypy; record dependency/environment limitations without weakening gates.
No migration, live database/Production/provider changes, push/merge or deployment.

## Release boundary

Task04 completion is not release readiness. Task05 snapshot conversion/column removal/recovery,
Task06 cross-feature/security/browser regression and Task07 final reconciliation remain necessary.
A Production release still requires explicit authorization and verified backup/recovery.

## Final result - 2026-12-11

547 focused tests across29 files PASS; final guide/metadata selection9 PASS. Strict mypy350
files PASS and Ruff lint/format10 edited Python files PASS. The new request/response/OpenAPI/
ORM/legacy-payload and guide cases pass; existing profile/preferences/completion/Matching/
Invitation/Current Buddy/Admin/security contracts remain green in this selection.
[Full result](../../project-knowledge/AVAILABILITY_REMOVAL_TASK_04_RESULT.md).
No live database or migration was run. Physical schema/snapshot/recovery remain Task05.
Task03 broader frontend regression completed1001/102files PASS on cached dependencies;
exact-lockfile and full migrated-system release gates remain Task06. Stop before Task05.
