# Chatbot UX Production release - 2026-12-02

Task: CHATBOT-UX-RELEASE-001. Status: CANDIDATE READY FOR BRANCH PUBLICATION / CI PENDING.
Production UX deployment is explicitly authorized. No external AI integration is authorized.

## Directly verified baselines

- Remote main: fac9efc0975f61995d1b60f55e0f44888a9ee8b8, verified through GitHub connector and browser.
- Vercel buddy-web-ver2: deployment dpl_7AS74No7qC3cAofWTJ6ybkJyVuUY, Ready/Production, source exactfac9efc,
  www.vgubuddyprogram.com listed as domain; project source dat1507/buddyWebVer2/main/apps/web.
- Vercel rollback dialog inspected and cancelled: currentfac9efc -> previous9ec2712,
  retained deployment dpl_4DkLGFcNZhC9HVxZYhPx1sL1qt1x. No rollback executed.
- Render owner-confirmed workspace VGU Buddy; service srv-db343ne7bikc73bjv910, repo buddyWebVer2/main,
  root apps/api, Auto-Deploy OFF. Current LIVE9ec2712978a874030a35479c9373de355cf0edb3,
  deploy dep-dbq1pm15efls739dljog. Previous retained f1d837be188eee878c013662c506e333ab5ce911,
  deploy dep-dbpkkv3rjlhs7389fe1g. New release rollback target will be current9ec2712.

## Source isolation and compatibility

The source worktree at1a42c94 contained unrelated historical docs and older versions of two Admin tests.
Candidate is exported from verified mainfac9efc and overlaid with only16 reviewed chatbot source/test files.
Existing source/root worktrees and staging are preserved. The two Admin tests are retained exactly as main.
Only two list-to-tuple constructor arguments in the new acceptance test were corrected for strict mypy;
application/runtime bytes remain identical to the owner-approved local UX implementation.

Frontend must deploy first: the new client accepts old replies and the new evidence-free greeting status;
old clients reject that status. Render remains OFF until frontend readiness/exact-SHA verification.
Then deploy exact approved main commit manually to Render, verify LIVE and actual EN/DE public flow.
No KB/provenance/retrieval engine, dependency, schema/migration, user account, secret or environment change.

## Candidate verification before publication

- 110 frontend tests/4 files PASS (90 chatbot plus20 current-main sidebar integration).
- Affected ESLint/Prettier, TypeScript and Production build PASS; existing large-chunk warning retained.
  Local installed Vite8.2.2; hosted CI must use the locked dependency install.
- 293 selected synchronous backend regressions PASS; 3 async cases deselected due the environment.
- Final source/acceptance80 PASS (includes17 conversation acceptance, overlapping with293).
- Existing retrieval benchmark/dataset/scoring64 PASS;23 provider-harness cases deselected.
- Strict full mypy app/alembic/tests350 files PASS; full backend Ruff PASS.
- API async retry remains BLOCKED before test coroutine starts: Windows Python3.14
  socket.accept -> _fallback_socketpair -> ProactorEventLoop; terminated at12s. No API PASS claimed.
- Local browser had been blocked by loopback restrictions; hosted Preview and CI are the next gates.
  No Production layout or new-UX smoke PASS claimed before deployment.
- Added-code secret pattern scan PASS. KB data/guide, retrieval/managed/provider modules,
  package/dependency/config files unchanged from main (line-ending-normalized where checkout requires it).

## Planned exact publication scope

The following source/test files plus the five listed task documents are the complete allowlist.
No .local fixture, artifact, node_modules, .agents, secret/config file or unrelated change is included.

- apps/api/app/schemas/chatbot.py
- apps/api/app/services/chatbot/intents.py
- apps/api/app/services/chatbot/language.py
- apps/api/app/services/chatbot/models.py
- apps/api/app/services/chatbot/presentation.py
- apps/api/app/services/chatbot/service.py
- apps/api/tests/test_chatbot.py
- apps/api/tests/test_chatbot_api.py
- apps/api/tests/test_chatbot_conversation.py
- apps/api/tests/test_chatbot_source.py
- apps/web/src/features/chatbot/chatbot-client.ts
- apps/web/src/features/chatbot/chatbot-panel.tsx
- apps/web/src/features/chatbot/chatbot-widget.test.tsx
- apps/web/src/features/chatbot/chatbot.css
- apps/web/src/locales/de/common.json
- apps/web/src/locales/en/common.json

Task documents:

- docs/implementation/task-index.md
- docs/implementation/tasks/CHATBOT-CONVERSATION-001.md
- docs/implementation/tasks/CHATBOT-UX-RELEASE-001.md
- docs/operations/chatbot-ux-release-2026-12-02.md
- docs/project-knowledge/chatbot/CONVERSATION_2026-12-02.md

## Release/rollback procedure

Publish a new release/chatbot-ux-20261202 branch on current main using the GitHub connector because
local Git network initialization is blocked. Inspect exact changed paths/tree and hosted Backend/Frontend
CI. Normal non-force expected-SHA main promotion only after gates pass. No PR/history rewrite is needed
under the documented direct-main promotion workflow. If main moves, stop and integrate without overwriting.

Vercel tracks main; verify new deployment Ready/approved commit/domain, then manually deploy backend
with Render Auto-Deploy still OFF. Verify new backend LIVE SHA and six required questions, fallback,
desktop/mobile and basic unrelated public health. Keep provider baselines above for recovery.
If a failure requires reverting both components, restore old backend9ec2712 first, then prior frontendfac9efc;
new frontend accepts old backend responses. Keep all database/KB state unchanged. Do not roll back a
frontend alone while a new greeting-producing backend remains active unless client compatibility is handled.

## Current boundary

No branch/main mutation or deployment has yet occurred at the time this candidate record is authored.
Branch publication, exact SHA/CI/deployment IDs and Production results will be recorded with newer evidence.
Phase 2 has not started; no AI model request or key/config action has been performed.

## Publication scope narrowed after automatic review

Automatic approval review rejected uploading the large existing validation.md operational archive,
even after its historical suffix was proven byte-identical to public main. That rejected upload is not
retried through another route. Four large control documents (handoff, plan, validation and chatbot README)
remain unchanged in the release tree. Their proposed task bookkeeping is preserved locally, alongside
the existing source worktree/root continuation records. The release publishes16 source/test files,
the task index and four dedicated task/assessment/evidence files (21 paths total). No historical archive
content is changed or removed. The dedicated evidence file supplies the published verification record.
