# CHATBOT-CONVERSATION-001

Status: IN PROGRESS — LOCAL IMPLEMENTED / ASSESSMENT COMPLETE / API AND BROWSER GATES BLOCKED (2026-12-02). Owner assigned by Pasted text(4).txt.

## Scope

Part A: inspect the deployed-lineage FAQ/guide pipeline, remove subtitle/source UI and technical introductions, supply friendly EN/DE welcomes/greetings and natural evidence-backed bilingual answers. Preserve managed FAQ precedence, source tracking, safety and bounded request controls. Test the eight owner scenarios, unknown facts, source edits, desktop/mobile interactions and affected regression tests.

Part B: research official current Gemini/Groq/OpenRouter quotas, pricing, privacy and model limits; document a recommended provider, grounded RAG/history proposal, security/fallback/cost/deployment plan. No external model integration yet.

## Boundary

Work in the existing clean admin-kb-release-record worktree at baseline 1a42c94 (latest local Knowledge Base release record). Original checkout is an older security branch with pre-existing documentation changes; preserve it. Creating an isolated Git worktree was denied by filesystem permissions before creation; do not request elevated access or change branches. No commit, push, Production, database, secret, provider or configuration changes authorized.

## Focused files

- apps/api/app/services/chatbot/{service,language,intents,owner_source,owner_retrieval,managed}.py
- apps/api/app/services/chatbot/sources/systemPrompt.txt (read-only)
- apps/api/app/services/chatbot/presentation.py (new)
- apps/api/tests/test_chatbot*.py; managed FAQ regression tests
- apps/web/src/features/chatbot/*; apps/web/src/locales/{en,de}/common.json
- docs/project-knowledge/chatbot/CONVERSATION_2026-12-02.md

## Acceptance

Natural supported food/laundry answers in EN/DE, friendly greetings, honest unsupported fallback; no source badges/counts/details/raw excerpts or technical disclaimers in normal chat. Internal provenance retained. Existing controls and FAQ/Admin behavior preserved. Model quality/latency and Production verification must not be claimed without execution.

## Verified continuation (2026-12-02)

Implementation and report: [conversation assessment](../../project-knowledge/chatbot/CONVERSATION_2026-12-02.md).
289 selected backend regressions, 17 final acceptance tests (overlapping), 64 offline benchmark checks,
90 frontend tests, lint/format/type/build PASS. Windows Python socketpair failure blocks async API/
provider-harness/Admin transport checks; loopback blocked in browser, responsive visual gate UNVERIFIED.
German supports reviewed six guide presentations plus existing bilingual FAQs; arbitrary newly edited
English guide text gets German fallback. No general translator or contextual follow-up implementation.

Next: complete only remaining async/real-browser acceptance in a permitted environment, review source-
matched German coverage, then owner review of AI/RAG recommendation. No permission to enable AI,
publish, deploy, change accounts/config/DB or use paid services. Existing passed gates need no repetition
without a new change/regression reason. Candidate uncommitted in this existing worktree.
