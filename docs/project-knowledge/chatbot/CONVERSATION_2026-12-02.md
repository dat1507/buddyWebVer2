# Assistant conversation improvements and Generative AI assessment

Date: 2026-12-02 (Asia/Saigon). Task: CHATBOT-CONVERSATION-001.
Baseline: 1a42c94, existing admin-kb-release-record worktree. No publication or deployment.

## Current architecture and diagnosis

React's floating widget calls POST /api/chatbot/query through the existing validated transport.
The browser keeps at most 20 displayed turns in component memory, clears on request and aborts
pending work on close. It sends only the current question. Neither the API schema nor the provider
request currently carries conversation history; follow-ups are independent questions.

FastAPI's protection middleware validates JSON/content type/body size/500-character questions,
enforces per-client/global admission, two concurrent local workers and a default 2-second deadline.
The runtime first obtains a bounded managed FAQ snapshot (existing separate public FAQ storage/cache),
then runs the local service. Built-in bilingual FAQs use lexical matching; canonical guide passages
use EN/DE intent synonyms, required-word coverage, location constraints, ambiguity and policy gates.
Exact source hashes and line ranges support reloads and provenance. Managed FAQs replace matching
built-ins or exact standalone aliases under the existing safe precedence rules.

The default service excludes legacy manually copied historical entries in favor of the canonical
systemPrompt.txt. Its leading personality/instruction text is classified as instructions, not facts.
A future model must never receive that file wholesale as its system instruction.

The immediate defect was in service._source_answer: it concatenated a verification disclaimer,
section heading and raw English passage even for German questions. chatbot-panel.tsx then added
status badges, source counts and expandable provenance/links. There is a provider protocol and
an offline evaluation harness, but DisabledProvider is never called by the live service.
CHATBOT_AI_ENABLED is constrained to false; setting it to true currently invalidates configuration.

## Local changes

| File                                                                     | Purpose                                                                                                                                                                                                                                               |
| ------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| apps/api/app/services/chatbot/presentation.py                            | Source-matched reviewed EN/DE food, D9 food, laundry, bag identification/collection and outdoor-sports wording; whole-utterance greetings; clean English prose presentation; reject unsupported translations/fragments/tables.                        |
| apps/api/app/services/chatbot/service.py                                 | Return conversational text instead of disclaimer/quote blocks; natural uncertainty for conflicts/current sensitive details; keep citation hashes/lines/statuses internal to the response data; route greetings without pretending they have evidence. |
| apps/api/app/services/chatbot/language.py                                | Recognize greeting/help forms including hallo/kannst/helfen.                                                                                                                                                                                          |
| apps/api/app/services/chatbot/intents.py                                 | Recognize greeting fillers inside factual questions; remove source terminology from optional intent clarification.                                                                                                                                    |
| apps/api/app/services/chatbot/models.py; apps/api/app/schemas/chatbot.py | Add a greeting outcome with no supporting citations.                                                                                                                                                                                                  |
| apps/web/src/features/chatbot/chatbot-client.ts                          | Accept and validate greeting responses while preserving all source validation.                                                                                                                                                                        |
| apps/web/src/features/chatbot/chatbot-panel.tsx                          | Remove subtitle, eyebrow/scope text, source badges/details/counts/links; keep safe text rendering, controls, focus and mobile isolation; localize request errors using question language.                                                             |
| apps/web/src/features/chatbot/chatbot.css                                | Remove obsolete source/subtitle/disclaimer styles and hide the empty welcome wrapper once chatting.                                                                                                                                                   |
| apps/web/src/locales/en/common.json; apps/web/src/locales/de/common.json | Friendly localized welcome/loading copy; remove obsolete chatbot source copy.                                                                                                                                                                         |
| apps/api/tests/test_chatbot_conversation.py                              | Eight requested scenarios, bilingual evidence equivalence, stale translation prevention, restricted questions and honest German fallback.                                                                                                             |
| apps/api/tests/test_chatbot.py; apps/api/tests/test_chatbot_source.py    | Update the superseded quote/disclaimer contract while retaining source reload, policy, conflict, provenance and constraint coverage.                                                                                                                  |
| apps/api/tests/test_chatbot_api.py                                       | Exercise new scenarios through real ASGI transport and existing request protection.                                                                                                                                                                   |
| apps/web/src/features/chatbot/chatbot-widget.test.tsx                    | Assert hidden provenance, greeting contract, localized errors and existing keyboard/mobile/request controls.                                                                                                                                          |
| Task/control-plane/validation records                                    | Current scope, executed results and continuation boundary.                                                                                                                                                                                            |

No knowledge source, managed FAQ, database, dependency manifest, provider configuration or unrelated
feature was edited. Ordinary answers have no automatic verification disclaimer. Specific current
fees/rules/conflicts still receive a relevant, natural uncertainty response. Backend metadata remains
in the API payload for compatibility/audit, but is not rendered. This is presentation hiding, not a
claim that provenance is secret or unavailable in developer tools.

## Provider comparison

Official public pages checked on the date above. Quotas/model access can change; organization/project
console limits must be recorded before a provider pilot. No account/key/model request was used here.
Published token speeds are vendor throughput figures, not measured end-to-end BuddyWeb latency.

| Candidate                                                       | Free quota and restrictions                                                                                                                                                             | EN/DE quality and context                                                                                                                                          | Latency/integration                                                                                  | Privacy and growth                                                                                                                                                                                                            |
| --------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Groq openai/gpt-oss-20b                                         | Published free table: 30 RPM, 1,000 RPD, 8,000 TPM, 200,000 TPD; all ceilings apply. Exact organization limits can differ.                                                              | Multilingual capability advertised; 131,072-token context. Campus-specific German accuracy still needs a bilingual evaluation.                                     | Published ~1,000 tokens/s; direct OpenAI-compatible HTTP chat endpoint fits an async Python adapter. | Usage metadata retained; inference content not retained by default, with reliability/abuse exceptions up to 30 days; all customers can enable ZDR. A paid migration exists. [G1][G2][G3][G4]                                  |
| Google Gemini 3.5 Flash-Lite                                    | Free input/output advertised; project/model RPM/TPM/RPD must be checked in AI Studio. No guaranteed numeric project quota can be asserted here.                                         | Positioned for translation; 1,048,576 input-token limit, 65,536 output-token limit. German evaluation remains required.                                            | Native REST adapter; lightweight model positioning suggests suitability, but latency is unmeasured.  | Unpaid-service terms permit product improvement/human review and prohibit submitting sensitive/confidential/personal information; regional/account exceptions apply. Paid migration changes data-use terms. [M1][M2][M3][M4]  |
| OpenRouter openai/gpt-oss-20b:free / pinned eligible free model | :free variants: 20 RPM, 50 RPD without purchase; 1,000 RPD after buying $10 credits (documented fee allowance starts at $9). Failed attempts count. Model/provider availability varies. | Context and EN/DE quality follow the selected model; GPT-OSS-20B listing advertises 131,072 context. A random free router would make evaluation less reproducible. | OpenAI-compatible adapter, but another routing hop; no latency measured.                             | Router logging controls and upstream provider retention/training both matter. Restrict providers/no-training/ZDR and reject if routing leaves no eligible endpoint. Free capacity is not a production guarantee. [O1][O2][O3] |

Do not select Gemini 2.5 Flash-Lite or Groq Llama 3.3 solely from older project notes:
the currently retrieved Google model page limits 2.5 access to previous active users, and the Groq
model list labels Llama 3.3 as Enterprise/contact-sales. [M5][G3]

## Recommendation and cost model

Recommend **Groq openai/gpt-oss-20b for a small, public-information-only RAG pilot**, contingent on
actual account quota, appropriate privacy settings and EN/DE grounding tests. This is an engineering
recommendation, not a measured quality ranking. Its published free ceilings are explicit and its
retention controls suit this use better than sending student questions to an unpaid service that may
use them for product improvement. Keep Gemini 3.5 Flash-Lite as the translation-quality comparator;
choose it instead only if the evaluation wins and its privacy/quota tradeoff is accepted.

Use a deliberately small generation allocation, initially 40-50 calls/day across the app, with local
FAQ answers outside that allocation. At 2,500 input + 500 billed output tokens per generated request,
200,000 TPD allows at most about 66 requests/day, and 8,000 TPM is already a tighter burst ceiling
than 30 RPM (about two whole requests/minute with margin). Reserve reasoning/system/history tokens.
Do not size capacity from RPD alone. Real traffic volume is unknown; observe counts before scaling.

Illustrative paid costs, USD, excluding taxes, hosting, tools, retries and other services:

| Model                 | Input/output per 1M tokens                           | 1,000 generated replies       | 10,000 generated replies                                     |
| --------------------- | ---------------------------------------------------- | ----------------------------- | ------------------------------------------------------------ |
| Groq GPT-OSS-20B      | $0.17 / $0.36 [G3]                                   | $0.605                        | $6.05                                                        |
| Gemini 3.5 Flash-Lite | $0.30 / $2.50 [M1]                                   | $2.00                         | $20.00                                                       |
| OpenRouter :free      | $0 / $0 while an eligible endpoint is available [O1] | Quota may prevent this volume | Requires quota/capacity planning; no automatic paid fallback |

Calculation: calls × ((2,500 × input price + 500 × output price) / 1,000,000).
For reasoning models the 500 must cover all billed output, including hidden reasoning where charged;
actual cost rises if the cap/usage is larger. On free-only setup, exhausted quota means local fallback,
not an automatic bill. Do not add a payment method, buy credits, auto-upgrade or change provider
settings as part of this task. Self-hosting a model on the existing small API instance is unsuitable;
it would require new memory/compute and defeat the minimal-infrastructure objective.

## Proposed RAG integration (not implemented)

1. Validate question/history against an additive versioned request contract. Detect explicit EN/DE
   intent first; use the latest unambiguous conversation language for short follow-ups, then selected
   UI locale. Mixed/uncertain language can ask a brief clarification.
2. Recover only a bounded public topic from up to three recent user/assistant turns. Treat client
   history as untrusted text, never authoritative evidence or a system-role instruction. Re-run
   retrieval with the topic and new constraints; an earlier answer cannot supply a new fact.
3. Keep verified FAQ/managed answer precedence. For other VGU queries retrieve at most three relevant
   public passages from the existing canonical index, preserving snapshot hash/lines internally.
   Separate instruction, sensitive, time-dependent and conflicted passages before generation.
4. When evidence is absent/conflicting or the question asks for unverified current fees/rules, return
   the localized natural fallback/contact route directly. Do not use general model knowledge to fill
   VGU-specific gaps. Ordinary greeting/help needs no model request.
5. Build a new trusted system instruction: answer in the resolved language, use only delimited
   evidence, no source labels/raw excerpts, preserve named locations and qualifiers, say when unknown.
   Send question, minimal redacted public history and selected facts; never send the whole guide,
   identity/cookies/profiles/matching/invitations/private chats. No web, SQL, account or other tools.
6. Invoke one bounded async provider call. Parse a small structured reply containing language, answer
   and supporting passage IDs. Reject unexpected IDs, URLs/numbers, wrong language, empty/oversized
   output and metadata leakage. Mechanical checks do not prove semantic grounding: evaluate human
   bilingual fact fidelity before launch and continue sampling safe/redacted results.
7. Return only clean answer text in the widget. Attach supporting evidence internally, with a distinct
   generated mode/status if the contract needs it. Cache only safe public answers keyed by language,
   normalized question, source version and relevant topic; never cache PII-bearing requests.

```mermaid
flowchart TD
  Q["Question and bounded history"] --> V["Validate, redact and resolve language"]
  V --> R["Retrieve public VGU evidence"]
  R --> D{"Sufficient evidence?"}
  D -->|No| F["Localized fallback"]
  D -->|Yes| G["Bounded model call"]
  G --> C{"Valid, grounded reply?"}
  C -->|No| F
  C -->|Yes| A["Clean answer"]
  F --> UI["Chat widget"]
  A --> UI
```

Keep lexical retrieval for this small corpus initially; add bilingual aliases to fix measured recall
failures. A vector DB, paid embeddings, LangChain and a separate worker/service are not required.
If evaluation later shows semantic recall failures, evaluate local/optional embeddings under a new
contract; generation cannot compensate for retrieving the wrong evidence.

## Backend integration, security and rollout

Existing FastAPI/Render + static React/Vercel are architecturally sufficient for a small pilot using
outbound HTTPS. This is a code assessment, not a fresh provider/network/load verification. The current
2-second local deadline and thread-worker design are **not** ready to host an external call unchanged.
Use an async HTTP adapter with a reusable client; keep retrieval in the existing bounded path. Define
an AI-specific end-to-end budget (proposed 5-8 seconds), connect/read timeouts and browser cancellation,
then load-test against the actual instance. No unbounded thread per model call or automatic retry loop.

The current AI flag deliberately rejects true; simply adding an API key/enabling the flag will fail.
A future assigned implementation must update settings, service orchestration, schemas, client mode
validation, history handling and tests together, with AI disabled by default and deterministic fallback.

**Proposed backend-only settings (none created by this task):** CHATBOT_AI_ENABLED=false,
CHATBOT_AI_PROVIDER=groq, CHATBOT_AI_MODEL=openai/gpt-oss-20b, GROQ_API_KEY, and validated numeric
AI timeout/daily-token/output/context/concurrency limits. API keys must use backend secret variables;
never VITE_ variables, Git, frontend bundles, logs or command arguments. A public anonymous endpoint
needs a shared global token/day budget if backend replicas are added; process-local counters alone
cannot enforce a provider-wide budget. Reuse existing Redis only if needed, with a new isolated key
prefix and fail-closed budget behavior; no new paid infrastructure is required initially.

On timeout/429/5xx/malformed/wrong-language/refused output, use the clean local bilingual answer when
available or honest localized fallback. Honor Retry-After/circuit-breaker cooldown. Exhaustion stops
calls until reset, with no automatic provider hopping or paid model substitution. Log aggregate status,
latency, token counts and evidence version, not prompts, identities or keys. PII redaction alone is not
perfect; scope the pilot to public questions and keep private account requests on the local boundary.

Migration order: (1) owner review of this assessment; (2) separately assigned offline provider adapter
and mock error/grounding/history tests; (3) authorized synthetic EN/DE live evaluation with no student
information; (4) owner quota/privacy decision and separate deployment approval; (5) backend-first
compatible rollout, frontend upgrade, bounded public smoke and budget observation. Rollback by
disabling generation and returning the deterministic local path. No database migration is needed for
client-memory-only history; persistent transcripts require a separate privacy/retention design.

Part A deployment needs no new environment variables, dependency or database migration. Its additive
greeting status requires frontend-first compatibility: publish the new client (accepts old and new
responses) before the new backend, or release atomically. An old client rejects greeting replies.
No deployment is authorized here. Recheck actual remote lineage/CI/provider state before a later release;
this worktree baseline is a local dated release record, not a claim of today's Production version.

## Limits and acceptance evidence

Results are filled after execution below. General model integration, model latency/quality, actual
account quotas, billing/privacy settings, hosted CI and Production are not tested. German presentation
is deliberately local and reviewed, not a general translator: the six listed passage pairs and
existing bilingual built-in/managed FAQs are supported. A newly added English-only guide paragraph
without a reviewed German presentation returns a German fallback. Source edits invalidate matching
translations rather than leave stale facts active. English prose can remain textually close to its
source after headings/formatting are removed; raw table/heading/metadata blocks are not displayed.
Natural multi-turn understanding remains a proposal. These are material limits of Part A, not a claim
that the full generative objective is already implemented.

## Official references

- [G1] [Groq rate limits](https://console.groq.com/docs/rate-limits).
- [G2] [Groq data handling](https://console.groq.com/docs/your-data).
- [G3] [Groq supported models and paid prices](https://console.groq.com/docs/models).
- [G4] [Groq GPT-OSS-20B model](https://console.groq.com/docs/model/openai/gpt-oss-20b).
- [M1] [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing), Gemini 3.5 Flash-Lite section.
- [M2] [Gemini active rate limits](https://ai.google.dev/gemini-api/docs/rate-limits).
- [M3] [Gemini 3.5 Flash-Lite model](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite).
- [M4] [Gemini additional terms](https://ai.google.dev/gemini-api/terms).
- [M5] [Gemini 2.5 model access note](https://ai.google.dev/gemini-api/docs/models/gemini-2.5-flash-lite).
- [O1] [OpenRouter free model limits](https://openrouter.ai/collections/free-models).
- [O2] [OpenRouter data collection](https://openrouter.ai/docs/guides/privacy/data-collection).
- [O3] [OpenRouter GPT-OSS-20B free listing](https://openrouter.ai/openai/gpt-oss-20b:free).

## Executed verification and remaining gates

| Check                                                                                                                               | Result                                                                                                                                                                                                                                                                                                                                                                            |
| ----------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Eight owner scenarios plus equivalent-source/unknown/stale-translation/security cases and standalone/replacement managed EN/DE FAQs | 17 PASS (test_chatbot_conversation.py). This includes 13 tests overlapping the selected regression run below; counts are not additive.                                                                                                                                                                                                                                            |
| Selected source/FAQ/history/catalog/service regressions                                                                             | 289 PASS, 3 deselected. Selection excludes the two async catalog tests and the unchanged disabled-provider asyncio test because event-loop initialization is blocked. Run preceded the four added managed precedence tests, which passed in the 17-case final run.                                                                                                                |
| Existing offline retrieval benchmark and dataset/scoring checks                                                                     | 64 PASS, 23 deselected (the provider-harness async group was not runnable here).                                                                                                                                                                                                                                                                                                  |
| Frontend chatbot client/entry/widget                                                                                                | 90 PASS across 3 files, including mobile semantics/isolation/focus wrapping, cancellation, retry/rate limit, escaping, greetings and hidden source metadata.                                                                                                                                                                                                                      |
| Frontend TypeScript, affected ESLint and Prettier                                                                                   | PASS.                                                                                                                                                                                                                                                                                                                                                                             |
| Frontend production build                                                                                                           | PASS; existing large-chunk advisory remains. Uses available local node_modules (Vite 8.2.2); no fresh frozen-lock dependency install was run.                                                                                                                                                                                                                                     |
| Python affected Ruff lint and format                                                                                                | PASS, 10 files.                                                                                                                                                                                                                                                                                                                                                                   |
| Strict mypy                                                                                                                         | PASS, 6 changed source modules.                                                                                                                                                                                                                                                                                                                                                   |
| Task index coverage                                                                                                                 | 272 files / 272 unique paths, zero missing/extra in this worktree.                                                                                                                                                                                                                                                                                                                |
| Whitespace and protected source hashes                                                                                              | git diff --check PASS; original canonical guide/built-in data/managed FAQ code unchanged.                                                                                                                                                                                                                                                                                         |
| Real ASGI HTTP transport / async provider harness / async Admin catalog                                                             | BLOCKED: Windows Python 3.14 cannot create asyncio's local socketpair in this restricted environment. A faulthandler trace stops in socket.accept -> socket._fallback_socketpair -> asyncio ProactorEventLoop before the test coroutine runs. Attempts interrupted; no API PASS claimed. Python launcher lists only 3.14; supported CI runtime 3.12 was not available through it. |
| Real browser responsive/visual acceptance                                                                                           | BLOCKED: loopback socket access denied to a shell probe; Brave could not connect to the Vite preview (refused/timed out). No desktop/mobile visual or overflow PASS is claimed. Tests above cover DOM behavior, not actual layout.                                                                                                                                                |
| Live model / provider quotas / hosted CI / Production                                                                               | NOT RUN. No key, paid service, account, network policy, provider configuration or deployment changed.                                                                                                                                                                                                                                                                             |

Useful repeat commands from the corresponding apps directory, once required environment access exists:

```text
# apps/api
python -m pytest tests/test_chatbot_conversation.py -q
python -m pytest tests/test_chatbot.py tests/test_chatbot_historical.py tests/test_faq_catalog.py tests/test_chatbot_source.py tests/test_chatbot_conversation.py -m "not anyio" -k "not missing_or_failing_provider" -q
python -m pytest tests/test_chatbot_evaluation.py -k "versioned_benchmark_behavior or dataset_is_separate or dataset_rejects or scoring_counts or scoring_deterministic" -q
# Remaining async transport/regressions, not PASS here:
python -m pytest tests/test_chatbot_api.py tests/test_chatbot_evaluation.py tests/test_faq_catalog.py -q
# apps/web
npm test -- src/features/chatbot
npm run typecheck
npm run build
```

The initial runs surfaced obsolete assertions requiring raw quotes/untranslated German and treating
Hallo as an unknown language; these assertions now reflect the assigned conversational contract.
A greeting requires its own additive status because the existing client correctly requires factual
answer statuses to carry evidence; greeting responses must not fabricate citations. Other contracts
and protections remain in place. The original checkout's dirty edits are preserved.

Current task status: **IN PROGRESS — local implementation and assessment ready; async transport and
real-browser acceptance blocked; general German translation limited as documented above.** Do not
close all acceptance gates or release this candidate based only on the passing synchronous checks.

Root checkout continuation links and task coverage also validated: 257/257 paths. Its full diff whitespace check reports pre-existing whitespace/EOF issues in older dirty documentation; those user changes were preserved. The task worktree whitespace check passes.
