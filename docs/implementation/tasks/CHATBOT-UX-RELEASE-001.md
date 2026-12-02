# CHATBOT-UX-RELEASE-001

Status: IN PROGRESS - authorized release preflight, 2026-12-02.

Owner explicitly authorizes publishing and Production deployment of the existing local
CHATBOT-CONVERSATION-001 UX changes, followed by verification. Phase 2 AI assessment may start only
after Phase 1 deployment and Production verification have been reported. No model integration,
provider configuration, key creation or paid service is authorized.

## Source and release boundary

Source is the existing admin-kb-release-record worktree at1a42c94 with reviewed uncommitted UX changes.
Root security checkout has unrelated dirty documentation and untracked historical work; preserve all.
Only the explicit source/test manifest and task-related documentation may be included. Exclude all
.local fixtures/builds/node_modules, .agents, prior unrelated commits and any credential/config/data.
No retrieval architecture, KB source, provenance schema semantics, DB/migration or dependencies change.

Read [source assessment](../../project-knowledge/chatbot/CONVERSATION_2026-12-02.md) and
[current release evidence](../../operations/chatbot-ux-release-2026-12-02.md).

## Execution

Verify fresh remote main and current Vercel/Render SHA, rollback and service identity. Rebase only
through isolated normal integration on current main; preserve source and unrelated work. Use an
isolated release branch if necessary, passing exact candidate CI before main promotion. No force push.
Frontend-first deployment is mandatory: new client accepts old/new contracts; old client rejects
new greeting status. Keep Render Auto-Deploy OFF and manually deploy exact backend only after the
compatible frontend is verified. No flag/env/config/schema mutation needed. Retain rollback points.

Run relevant frontend/backend/acceptance tests, lint/typecheck/build against the actual candidate.
Investigate prior socket restriction without weakening security. Verify desktop/mobile and actual
EN/DE/fallback through a safe preview if local blocked. Six specified Production questions must be
checked after deployment; local fixtures cannot prove Production PASS. Record limitations honestly.

## Stop/continuation

Initial Git ls-remote fails: getaddrinfo() thread failed to start. Remote SHA unknown; local origin/main
fac9efc is historical only. GitHub connection requested. Render connector UNAUTHORIZED; reauth requested.
Do not publish/deploy until actual source/host baseline and exact-SHA CI/rollback can be verified.
Do not begin Phase 2 while Phase 1 remains blocked. Owner authorization persists after access recovery.

## New verified continuation

Remote mainfac9efc verified through connected GitHub; Vercel exactfac9efc/Ready/www and rollback dialog
verified. Render current9ec2712 LIVE/OFF confirmed in owner-selected VGU Buddy workspace.
Isolated exported candidate retains current-main Admin tests; only two acceptance-test constructor
argument types corrected. All available candidate gates in the release evidence pass; async local socket
restriction persists. Proceed with branch-only publication and hosted exact-SHA CI/Preview first.
