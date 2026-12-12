# VGU Buddy API

2026-11-01 chatbot note: [Phase 3.5 readiness](../../docs/project-knowledge/chatbot/PHASE_3_5.md)
records local security/runtime/artifact verification and RELEASE NO-GO pending current-release
integration/hosting gates. Container raw access logs are disabled; structured metadata remains.
CLI uses UTF-8 input/output and the canonical guide plus verified supplementary FAQs; older Phase 3.1
prototype descriptions below are historical. No chatbot release is authorized by this note.

FastAPI backend for the VGU Student Companion Platform.

## Availability removal API contract (local candidate)

The candidate profile GET/PUT contracts do not expose or accept `availability`. A legacy field,
including explicit null, receives sanitized422 without applying other fields. Activities and
matching opt-in remain supported with optimistic version checks and existing CSRF/owner access.
Recommendations, invitations and current Buddies use exactly four contributions: Interests40,
Activities35, Study Program20 and Language5, without comparison-week metadata. The ORM no longer
maps the schedule column. Forward revision `0028_remove_availability` converts retained stored snapshots and removes
only the obsolete physical column/check. Local migration, full/targeted recovery and Semester
compatibility have been verified. This does not mean Production was migrated: do not deploy the
four-signal reader onto unconverted data. Downgrade recreates empty schema only; protected original
values and a coordinated rollout/recovery plan remain mandatory.
See the [current contract](../../docs/project-knowledge/AVAILABILITY_REMOVAL_CURRENT_CONTRACT.md)
and [exact local validation](../../docs/operations/availability-removal-exact-validation-2026-12-11.md).
Hosted/release gates remain open; no Production release is authorized by these local checks.

## Local setup

```bash
python3.12 -m venv .venv
python -m pip install -r requirements-dev.lock
python -m pip install --no-deps -e .
```

On Windows, use `py -3.12 -m venv .venv` for the first command. `requirements.lock` contains the
runtime-only dependency set; `requirements-dev.lock` adds the checked development, build, and audit
tools. Both files are generated from `pyproject.toml` with Python 3.12 and pin transitive versions.

Activate the virtual environment, then run:

```bash
uvicorn app.main:app --reload
```

FastAPI exposes its interactive documentation at `/docs` and its OpenAPI schema at
`/openapi.json`.

## Local chatbot

Local Phase 3.1 chatbot: pipe one public-information question into
`python -m app.services.chatbot` from this directory. It returns a bounded JSON answer with
references, using packaged EN/DE FAQs only. See the [prototype guide](../../docs/project-knowledge/chatbot/README.md).
Phase 3.3 also provides `POST /api/chatbot/query`, default OFF, using that same retrieval service.
See the [API guide](../../docs/project-knowledge/chatbot/PHASE_3_3.md) for PowerShell start/call
commands, typed sources, feature flags, bounded process-local limits and verification results.
No AI provider or private-data tool is enabled; no chatbot deployment is authorized by this task.

## Credentialed CORS

The API accepts browser credentials only from the exact origins in `CORS_ALLOWED_ORIGINS`.
The value is a comma-separated list of HTTP/HTTPS origins without paths, queries, fragments,
credentials, or wildcards. When the variable is absent, local development permits only
`http://localhost:5173` and `http://127.0.0.1:5173`.

Production should set the first-party frontend origin explicitly. Credentialed requests permit
only `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, and `OPTIONS`, with `Accept`, `Content-Type`, and
`X-CSRF-Token` request headers. Unknown origins, methods, and headers fail CORS preflight checks.
Same-site production deployments should still keep the exact public frontend origin configured so
an accidental cross-origin topology change does not broaden access.

## Quality checks

```bash
python -m pip check
pytest
ruff check .
mypy app alembic tests
python -m build --no-isolation
python -m alembic -c pyproject.toml history
python -m alembic -c pyproject.toml heads
python -m pip_audit --strict -r requirements.lock
```

After an intentional dependency change, regenerate both lockfiles with the `pip-tools` version in
the development dependency set:

```bash
python -m piptools compile --allow-unsafe --strip-extras --output-file requirements.lock pyproject.toml
python -m piptools compile --allow-unsafe --extra dev --strip-extras --output-file requirements-dev.lock pyproject.toml
```

## Database configuration

Copy `.env.example` into your deployment secret manager or an ignored local `.env`. The application
does not auto-load `.env` files. Docker Compose reads it only when passed with `--env-file`; supply
the database URLs directly to the relevant Python process:

- `DATABASE_URL` is read only by FastAPI. Use the dedicated `vgu_buddy_runtime` login created by the
  first migration, set its strong password outside source control, and copy the appropriate
  direct/session/transaction connection string from Supabase Connect.
- `DATABASE_MIGRATION_URL` is read only by Alembic. Use the privileged direct connection; never use
  the transaction pooler for DDL or expose this value to the API process.
- `SUPABASE_URL` and `SUPABASE_SECRET_KEY` are read only by the backend Storage service. The URL must
  use HTTPS outside localhost. The secret/service-role key must stay in the deployment secret
  manager and must never use a frontend `VITE_` prefix.
- `RESEND_API_KEY` and `EMAIL_FROM_ADDRESS` are read only by the transactional email worker. Use a
  send-only provider key and a verified sender identity; keep both out of frontend builds and Git.
- `PUBLIC_APP_BASE_URL` is the exact HTTPS browser origin used for verification links.
  `EMAIL_VERIFICATION_SEALING_KEY` is a dedicated URL-safe base64 key that decodes to exactly 32
  random bytes. Both the API and email worker need these values; the key stays server-only.

Remote URLs must use TLS. Port 6543 is treated as transaction pooling: SQLAlchemy's local pool and
prepared-statement caches are disabled. Direct/session connections use a bounded application pool.
Localhost may explicitly use `sslmode=disable` for the BE-005 development database only.

## Model foundation

All persisted application models inherit `app.models.Base`. The base pins their tables to the
non-exposed `app_private` schema, gives Alembic deterministic constraint names, and provides:

- `id`: native UUID primary key with application and PostgreSQL generation fallbacks.
- `created_at`: non-null timezone-aware creation timestamp generated by PostgreSQL.
- `updated_at`: non-null timezone-aware timestamp generated on insert and included automatically in
  SQLAlchemy updates when the caller does not supply a value.
- `deleted_at`: nullable timezone-aware soft-delete marker.

`deleted_at` does not install an implicit ORM query filter or define a retention policy. Services
must apply the appropriate active/deleted predicate explicitly, and direct SQL writers must maintain
`updated_at` themselves. Domain tables and their migrations remain owned by their corresponding
implementation tasks.

`app.models.UserRole` defines the only supported application roles: `USER` and `ADMIN`. It is a
string enum so persistence and future API schemas share the exact uppercase contract.

`app.models.User` maps the backend-owned account record in `app_private.users`. Email is required
and unique, only `password_hash` is persisted, and the native `app_private.user_role` value defaults
to least-privilege `USER`. New rows default to active and unverified; `last_login` remains nullable
until a successful login. Role and active-state lookup indexes are declared in metadata, while the
email unique constraint supplies its own PostgreSQL index instead of creating a duplicate.

Alembic revision `0002_users` creates the enum, table, constraints and indexes. It explicitly keeps
`PUBLIC` and Supabase Data API roles out, grants the backend runtime role only table CRUD and enum
usage, and enables RLS with one all-row policy scoped to `vgu_buddy_runtime`. The policy is broad
inside that backend role because FastAPI is the only auth authority; browser/Data API roles receive
no policy or database privileges.

Revision `0003_refresh_sessions` adds backend-only `app_private.refresh_sessions`. Each row represents
one session family and stores its current refresh `jti`, owning User, expiry, and nullable revocation
time. The migration applies the same runtime-only privileges and RLS boundary; browser/Data API
roles receive no table access or policy.

Revision `0004_audit_logs` adds backend-only `app_private.audit_logs` for attributable Admin actions.
The runtime role has only `SELECT` and `INSERT`, with matching RLS policies; it cannot update or
delete audit rows. Actor/time and resource indexes support bounded history lookups. Domain services
call `app.services.audit_logs.record_audit_log` with the same `AsyncSession` as their mutation, then
the endpoint commits once. The service flushes without committing, rejects non-Admin actors,
normalizes JSON-safe values, and redacts credential/token/signed-URL and profile-content fields.
Callers must not perform external network work inside that short database transaction.

## Transactional email outbox

Revision `0009_transactional_outbox` adds the private
`app_private.transactional_outbox` table. A business service calls
`app.services.email_outbox.enqueue_transactional_email` with its existing `AsyncSession`, then the
caller commits the business change and outbox row together. Enqueue only flushes; it never commits
or performs provider I/O. Payloads contain JSON-safe template inputs only. Do not persist raw
verification tokens, credentials, rendered subjects/bodies or provider responses.

The worker leases ready rows with `FOR UPDATE SKIP LOCKED`, commits the lease before provider I/O,
and reuses the event idempotency key for every attempt. Retryable failures use bounded exponential
backoff and become terminal after five attempts; `failed_at` and a sanitized `last_error_code`
provide database observability. Expired five-minute leases are recoverable by another worker.
Templates are a server-owned allowlist; clients cannot select a template. The verification renderer
decrypts its AES-GCM sealed token only in worker memory, builds a plain-text link from the configured
HTTPS origin, and rejects malformed, tampered, or expired payloads. Neither the raw token nor the
rendered link is stored in the outbox.

Configure `RESEND_API_KEY`, `EMAIL_FROM_ADDRESS`, `PUBLIC_APP_BASE_URL`, and
`EMAIL_VERIFICATION_SEALING_KEY` in the worker process, then run:

```bash
python -m app.cli email-worker
python -m app.cli email-worker --once --batch-size 20
```

The provider adapter sends plain text through a fixed HTTPS endpoint and suppresses response bodies,
recipient addresses and rendered content from errors and representations. For disposable local
acceptance, create an empty loopback database named `mail001_acceptance`, set
`MAIL001_TEST_DATABASE_URL` only in the test process, and run
`pytest -q tests/test_email_outbox_live.py`.

An authenticated current USER requests or resends verification with
`POST /api/auth/email-verification/request`. The unsafe request requires session CSRF and the shared
per-user/IP rate limits. It always returns the same generic response for unverified and already
verified USERs. For an unverified USER, token supersession and the sealed outbox event commit in one
database transaction; delivery happens afterward.

The verification page submits only the opaque token to
`POST /api/auth/email-verification/confirm` using an authenticated current USER session and session
CSRF. One valid, unexpired token atomically consumes itself and stamps the unchanged current email;
expiry, replay, changed email, wrong session owner, and inactive/deleted accounts share one generic
error. Success returns only `email_verified` plus the fixed internal `/user` destination. The API
does not accept a redirect target and never returns or logs the token.

An authenticated current USER changes their address with `POST /api/auth/email/change`, providing
only `new_email` and `current_password` under session CSRF and the shared per-user/IP limits. The
backend canonicalizes the unique replacement, verifies the current password, clears
`email_verified_at`, supersedes the prior verification token, and enqueues a verification message
to the replacement address in one transaction. Duplicate/same-address conflicts are generic. The
response returns the refreshed sanitized user projection; existing cookie sessions remain valid and
reload from current database state, while Buddy capabilities lock immediately until confirmation.
The operation keeps the same User ID and does not delete profile or future Buddy/chat records.

## Shared image storage

After applying Alembic, run the idempotent server-only Storage API command with `SUPABASE_URL` and
`SUPABASE_SECRET_KEY` configured:

```bash
python -m app.cli configure-storage
```

It creates or updates private `profile-images` and `event-media` buckets plus the public promotional
`event-slider-images` bucket. Each accepts only JPEG, PNG and WebP and has a 5 MiB server-side limit.
Revision `0005_storage_buckets` separately installs four restrictive policies that deny `anon` and
`authenticated` object operations in these buckets even if another permissive policy is added; the
backend secret maps to `service_role` and bypasses RLS. Bucket mutation intentionally uses the
Storage API instead of writing Supabase's `storage.buckets` metadata table. Public slider retrieval
uses the bucket's public delivery path, while profile and event media use backend-issued signed URLs
with a maximum five-minute lifetime. On plain local PostgreSQL, the policy block is skipped so the
existing backend development database remains usable.

Revision `0006_profile_catalogs` creates the canonical profile, Interest/Language catalogs,
normalized profile selections and private photo metadata. All tables retain the private-schema,
runtime-only RLS boundary. Stable catalog codes are the API contract; labels remain localized data.
The migration seeds common interests/hobbies and spoken languages with `ON CONFLICT (code) DO
UPDATE`, while deliberately preserving an existing row's `is_active` state and identifier. Extend a
catalog through a new data migration using the same upsert pattern: never reuse a code for another
meaning, never replace an Interest UUID, and deactivate obsolete values instead of deleting them.
This keeps imports idempotent and lets backend catalog endpoints expose new values without a
frontend release.

For destructive BE-010 migration acceptance, provision an empty disposable loopback database named
`be010_acceptance`, set `BE010_TEST_DATABASE_URL` to its privileged `postgres` connection URL, and
run `python -m pytest tests/test_profile_migration_live.py -q`. The test creates and drops the full
application schema and runtime role, proves owner/catalog-pair/avatar uniqueness against PostgreSQL,
then completes a downgrade/re-upgrade cycle. It rejects any non-loopback host, other database name,
or non-`postgres` role and must never target development or production data.

Domain upload endpoints must invoke `app.services.image_storage` only after application authorization
and CSRF checks.
It verifies the filename extension, declared MIME, magic signature and decoded format; fully decodes
and metadata-free re-encodes the image; rejects SVG and animated content; and enforces 4096x4096,
decoded-pixel and processed 5 MiB limits. Bucket selection is a server enum, object keys are UUIDv4,
upsert is disabled, and client paths or external image URLs are not accepted. Pillow is the only
added runtime dependency because header inspection alone cannot safely decode/re-encode images.

`replace_image_reference` uploads a new object before staging its database metadata, commits that
reference once, rolls back and deletes the new object if attachment fails, and only deletes an old
object after the commit and an explicit reference check. Post-commit or compensating-delete failure
does not restore a stale database reference; the orphan remains eligible for the retryable command:

```bash
# Dry-run is the default and never deletes.
python -m app.cli reconcile-storage

# Delete only managed UUID objects older than the guard after discovering DB references.
python -m app.cli reconcile-storage --apply --minimum-age-hours 24
```

Reconciliation discovers references only from `app_private` tables containing both `bucket` and
`object_key`; media models must keep those canonical column names. Apply mode refuses to run before
any such reference table exists, skips unknown/legacy keys, protects recently uploaded objects, and
returns nonzero when a deletion fails so the command can be retried. The command never prints object
keys, signed URLs, credentials or provider response bodies.

The preferred `sb_secret_...` key is sent only in the `apikey` header as required by current
Supabase API-key guidance. A legacy JWT-shaped `service_role` key additionally uses
`Authorization: Bearer` for migration compatibility.

The public registration, login, refresh, current-session and logout endpoints are implemented below,
together with verified-current-user and explicit role dependencies for protected routes. Frontend
session store is implemented in AUTH-004; AUTH-021 now integrates the client/bootstrap/forms/cache.

## Password hashing

`app.services.hash_password` creates a fresh bcrypt `2b` hash with cost 12, and
`app.services.verify_password` verifies a candidate using bcrypt's constant-time comparison. The
service preserves the password exactly: it does not trim, normalize, log, or store plaintext.

Bcrypt accepts at most 72 bytes. The service measures the UTF-8 encoded value, accepts exactly 72
bytes, and rejects longer values instead of truncating them. Hash creation raises
`PasswordHashingError` for an empty or overlong password; verification fails closed with `False`
for those candidates and for malformed stored hashes. The registration schema adds the product
minimum of 8 characters while preserving this shared technical maximum; future password-change
schemas must enforce the same boundary.

## Authentication service

`app.services.register_user` trims, validates and case-folds ASCII email identities before storage,
hashes the password without modifying it, and always stages a least-privilege `USER`. It has no role
parameter, so public registration cannot create an Admin. PostgreSQL remains the race-safe authority
for unique email enforcement; a unique violation is rolled back and becomes the generic
`Account registration failed.` error without reflecting the address.

`app.services.authenticate_user` queries the canonical email, verifies bcrypt for both known and
unknown accounts, rejects inactive and soft-deleted users with the same generic
`Invalid email or password.` error, and stages the timezone-aware `last_login`. A fixed non-secret
cost-12 dummy hash keeps unknown-account failures on the expensive bcrypt path. It returns the
database User and its actual role; it neither accepts an expected login-page role nor creates JWTs.

Registration and authentication services flush but deliberately do not commit. AUTH-013 and
AUTH-014 own their request transactions, while login now stages its initial refresh-session row in
the same transaction. `verify_user_role` checks the current persisted active/deleted state and exact
`USER` or `ADMIN` role, returning only the generic
`Insufficient permissions.` failure. `app.api.dependencies.require_auth` now loads the current User
from a verified access-cookie session. `app.api.dependencies.require_role(UserRole.ADMIN)` (or the
exact `USER` equivalent) composes that identity with current database-role authorization.

## JWT and auth cookies

`app.services.create_token_pair` issues HS256 access and refresh JWTs for the same session. Access
tokens expire after 15 minutes and include the signed role; refresh tokens expire after seven days
and omit the role so rotation must use the current database role. Both token types have independent
`jti` values and share a `sid`. Verification pins the algorithm, issuer and audience, distinguishes
the token type, requires all temporal and identifier claims, and returns one sanitized error for
untrusted input.

Configure `AUTH_JWT_SECRET` with URL-safe base64 representing at least 32 random bytes. Generate a
dedicated value with `python -c "import secrets; print(secrets.token_urlsafe(48))"`; never reuse a
database password, API key or another application's signing key. The setting is lazy-loaded,
server-only and excluded from representations. It must never have a `VITE_` prefix.

Production defaults to `AUTH_COOKIE_SECURE=true` and uses host-only `__Host-` access/refresh cookie
names with `Secure`, `HttpOnly`, `SameSite=Lax`, `Path=/`, explicit lifetimes and no `Domain`.
Local HTTP development must explicitly set `AUTH_COOKIE_SECURE=false`; this switches to clearly
named `_dev` cookies and is not valid for production. Cookie-setting and clearing responses use
`Cache-Control: no-store`.

`prepare_refresh_rotation` verifies a refresh JWT and returns the consumed `jti` plus a replacement
pair with the same session ID and fresh access/refresh `jti` values. `rotate_refresh_session` adds
the stateful half: it row-locks the session family, compares the presented `jti`, and atomically
replaces it on success. A mismatch is reuse and permanently timestamps the family as revoked. It
also reloads the active, non-deleted User and current database role before issuing a replacement,
so role changes are reflected without trusting the old access-token role. Protected requests also
reload authoritative User state through `require_auth` rather than authorizing from that claim.

## CSRF protection

`GET /api/auth/csrf` creates a fresh one-hour pre-auth CSRF context. It returns the signed token as
`csrf_token` in a no-store JSON response and sets the same value in an HttpOnly cookie. The frontend
keeps the JSON value only in memory and sends it in `X-CSRF-Token` on registration, login, and every
other state-changing request. It must not copy this value into localStorage or sessionStorage.

Configure `AUTH_CSRF_SECRET` with a separate URL-safe-base64 value representing at least 32 random
bytes. Do not reuse `AUTH_JWT_SECRET`. Production uses the host-only
`__Host-vgu_buddy_csrf` cookie with `Secure`, `HttpOnly`, `SameSite=Lax`, `Path=/`, and no `Domain`;
the explicit local HTTP policy uses `vgu_buddy_csrf_dev` without `Secure`.

`app.services.verify_csrf_request` accepts only unsafe methods with exactly one matching signed
cookie/header pair and an exact allowlisted `Origin`. It falls back to the origin portion of
`Referer` only when `Origin` is absent. Pre-auth and authenticated tokens have separate scopes;
authenticated tokens are HMAC-bound to the refresh-session UUID and share its seven-day lifetime.
Successful login and session rotation endpoints must issue the session-bound form, while logout
must clear it. SameSite remains defense in depth and does not replace the signed token or source-
origin checks.

### Session CSRF recovery after reload (AUTH-021)

The readable JSON CSRF value is memory-only. Reload removes it while auth/CSRF HttpOnly cookies
remain. `/me` returns identity only; pre-auth `/csrf` cannot supply the session token required by
refresh/logout. `GET /api/auth/csrf/session` closes this gap without changing either contract.

Recovery requires an exact trusted Origin, or the existing Referer fallback only if Origin is
absent. Source validation and cryptographic cookie verification precede database access. It
prefers a verified refresh cookie (access may be expired), falling back to valid access when
refresh is missing/invalid, as logout does. It verifies the owner-bound persisted family is
present, non-deleted, non-revoked and unexpired; a refresh credential must also match current JTI.
Invalid/missing credentials or family yield generic no-store 401; database errors yield sanitized 503. Access fallback permits logout even without refresh; it does not issue refresh credentials.
No active-user/role/verification gate is added to recovery, so inactive accounts can still logout;
`/me` and refresh retain their authoritative User checks.

Success returns only `{"csrf_token": "..."}` with `Cache-Control: no-store`, `Pragma: no-cache`.
A valid same-session CSRF cookie is returned unchanged, without Set-Cookie. Missing/invalid/expired/
pre-auth/wrong-session CSRF is replaced using the existing signed session service and cookie policy.
Recovery never creates a session, rotates JWTs, updates JTI, extends family expiry or revives a
revoked family. Unsafe methods still require matching session cookie/header and trusted source.
The endpoint shares the existing 120/minute transport-IP gate. No CORS widening, cookie transport
change, dependency, database migration or runtime setting is required.

Frontend reload now calls recovery, then `/me`; access 401 permits one refresh and one `/me` retry.
The client retains only readable CSRF in memory and sanitized User in AUTH-004. Login/refresh/
logout cookie operations serialize in one tab; late identity/private responses are discarded on
logout/account-switch intent. Registration still uses the separate pre-auth context.

Focused unit/security and opt-in PostgreSQL checks:

```sh
python -m pytest tests/test_session_csrf_api.py -q
python -m pytest tests/test_session_csrf_live.py -q
```

The live suite requires `AUTH021_TEST_DATABASE_URL` only in the test process: loopback `127.0.0.1`,
database `auth021_acceptance`, least-privilege `vgu_buddy_runtime`, migrated to head. It refuses other
targets and commits synthetic accounts; never point it at populated development/production data.
It uses explicit test-only memory rate limiting; AUTH-020/024 shared Redis live checks remain
separate. Verification (2026-09-18): **25 focused + 3 PostgreSQL live PASS**; full backend **384
PASS / 10 existing Redis live SKIP**, frontend **175 PASS**, and a real local browser registration,
login, reload recovery and logout PASS. Database inspection confirms new USER and revoked family.

## Public registration

`POST /api/auth/register` accepts only `email`, `password`, and the strict JSON boolean
`consent: true`. It requires the pre-auth CSRF cookie/header pair from `GET /api/auth/csrf` and an
exact trusted `Origin` (or the existing safe Referer fallback). Invalid CSRF evidence returns the
same sanitized `403` before a database session is opened.

Passwords must contain at least 8 characters and no more than 72 UTF-8 bytes. Unicode and
whitespace are preserved; the API does not trim, normalize, silently truncate, or impose
composition rules. Request-validation responses omit raw input values so a rejected password is
not reflected in the response.

The server rejects unknown fields such as `role`, always persists an active, unverified `USER`, and
commits only after the service flush succeeds. Success returns `201 {"status":"registered"}` with
no user record, JWT, auth cookie, or authenticated session. An existing canonical email returns the
generic `409 {"detail":"Account registration failed."}`. The mandatory consent flag is a request
gate; if the product later requires durable legal-consent evidence, that ledger needs an explicit
model and migration rather than overloading the User row.

## Public login

`POST /api/auth/login` accepts only strict string `email` and `password` fields and requires the
same pre-auth CSRF cookie/header and exact trusted source-origin evidence as registration. Both the
student and Admin login pages use this endpoint; no page name or expected role is accepted from the
client. Unknown email, wrong password, malformed credentials, inactive accounts and soft-deleted
accounts all return the same no-store `401 {"detail":"Invalid email or password."}` response.

Successful authentication stages `last_login`, reads the authoritative database role, creates one
15-minute access JWT and one seven-day refresh JWT, and commits before exposing a session. The JWTs
are set only as HttpOnly cookies and never appear in JSON. The response contains the sanitized
`id`, canonical `email`, `role`, and `email_verified` fields plus a new readable CSRF value; the
matching CSRF cookie is rotated from pre-auth scope to an HMAC session-bound scope.

Login persists the initial refresh-session family in the same transaction as `last_login`; cookies
are attached only after that commit. `/api/auth/me` now exposes the sanitized current session
through the implemented access-cookie dependency, while AUTH-024 owns explicit logout and cookie
clearing.

## Refresh rotation

`POST /api/auth/refresh` has no request body. It reads the environment-specific HttpOnly refresh
cookie and requires the matching session-scoped CSRF header/cookie plus exact trusted source-origin
evidence. Missing, malformed, expired, revoked, wrong-user, and reused refresh credentials all fail
with the same no-store `401 {"detail":"Session is invalid or expired."}` response. Invalid CSRF
fails with the shared sanitized `403` before a database session is opened.

After cryptographic verification, the endpoint row-locks the persisted session family. Only the
currently stored refresh `jti` may rotate it; success replaces that value and expiry atomically,
commits, then sets fresh access/refresh cookies and a fresh session-bound CSRF context. The JSON
response contains only the current sanitized User and readable CSRF value. JWTs remain cookie-only.
Presenting an older valid refresh token records `revoked_at` and commits family-wide revocation, so
even the newest token from that family is rejected afterward.

Clients must single-flight refresh requests. Two concurrent requests with the same token are not
both legitimate rotations: after one consumes the `jti`, the second is treated as reuse and revokes
the family. AUTH-021 now supplies that tab-local frontend coordination. AUTH-024 implements explicit logout and cookie
clearing separately; a failed refresh does not claim logout behavior.

## Session logout (AUTH-024)

`POST /api/auth/logout` returns `204` with an empty body. It accepts identity only through auth
cookies, never a body, session ID or Authorization header. A valid refresh cookie is preferred so
expired access does not prevent logout. If refresh is missing/invalid, a valid access cookie may
identify the family. Either path requires the signed **session-bound** CSRF cookie/header and exact
trusted Origin/Referer, using the readable CSRF value from login/refresh. Missing, tampered,
wrong-session or pre-auth CSRF in an authenticated request returns generic no-store `403` before
opening a database session, without changing session state or cookies.

The service selects only the verified `sid` **and owning `sub`**, with the same PostgreSQL `FOR UPDATE`
lock used by rotation. Logout revokes the family even if the presented refresh JTI has rotated;
refresh-first and logout-first races both leave it revoked. Other session families remain valid.
Missing/deleted/already-revoked rows are idempotent no-ops with the same `204`. Revocation is committed
before expiring access, refresh and CSRF cookies with their original host-only Path/security scope.
No JWT/identity is returned; successful responses have `Cache-Control: no-store`, `Pragma: no-cache`.
Database operation errors roll back and return sanitized no-store `503` without clearing cookies or
claiming success. Unexpected internal errors remain generic `500`; no failure claims logout success.

When **neither auth cookie is cryptographically valid**, first obtain a new pre-auth context from
`GET /api/auth/csrf`, then submit logout with its header/cookie and trusted origin. This only cleans
cookies: it performs no database query/commit, does not use unverified JWT claims, and does not claim
server-side revocation. This is also the safe repeat flow after the browser removed all cookies.
Repeating a captured valid session request is safe too. An unprotected repeat request still fails
`403`. A configured database session factory is required even for anonymous cleanup, but it acquires
no database connection. Do not fetch pre-auth CSRF to replace session CSRF while valid auth cookies
remain: authenticated logout must use the login/refresh session token.

Logout has no active-account, email-verification, USER/ADMIN role or per-user quota gate. This permits
wrong-role admin-login cleanup and inactive-account logout. It shares the existing 120/minute IP
gate; exhausted IP quota returns `429`/Retry-After and unavailable limiter storage fails closed
`503`. Existing USER 120/minute and ADMIN 60/minute identity quotas on other routes are unchanged.

**Access-token limitation:** AUTH-017 checks access JWT + current User, not refresh-family state.
Clearing browser cookies ends the browser session and prevents refresh, but a previously copied
access JWT can remain usable until its 15-minute TTL plus 30-second verifier skew expires. Logout
does not provide immediate access-token denylisting. An in-flight refresh response can also arrive
after logout and set cookies, although its refresh family is revoked. AUTH-021 now serializes
refresh/logout/account switches within a tab, discards stale identity/data responses and clears
private queries while preserving public sliders. Its local browser/database and frontend tests
satisfy the combined client/cache acceptance; cross-tab locking is not claimed. The wrong-role
admin-login UI flow remains AUTH-023, after route guards. No new transport, schema migration,
runtime environment variable or backend dependency was added by logout or CSRF recovery.

Opt-in live acceptance requires **disposable** PostgreSQL (migrated to head with runtime-only
credentials) and Redis. Never use development/production data: these tests commit test accounts.
Set `AUTH024_TEST_DATABASE_URL` and `AUTH024_TEST_REDIS_URI` only for the test process, then run:

```sh
python -m pytest tests/test_auth_logout.py tests/test_auth_logout_live.py -q
```

Without both variables the five live cases skip explicitly; ordinary unit/security checks remain
enabled. Live tests cover USER/ADMIN cookie login, stale/current-token replay, inactive/unverified
cleanup, another family, owner mismatch, database health, and both lock orders. Race checks observe
`pg_stat_activity.wait_event_type = 'Lock'`, rather than assuming a mock represents database locking.
Security review references: [OWASP session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
and [PostgreSQL row locks](https://www.postgresql.org/docs/17/explicit-locking.html#LOCKING-ROWS).

## Protected-route authentication

`app.api.dependencies.require_access_claims` reads only the environment-specific HttpOnly access
cookie and verifies its signature, algorithm, issuer, audience, type, subject, session identifier,
token identifier, role shape, and exact lifetime before the database dependency opens. Missing,
malformed, expired, or wrong-token-type credentials return the same no-store
`401 {"detail":"Authentication required."}` response.

`app.api.dependencies.require_auth` then queries only the signed subject and returns an active,
non-deleted database User. Body fields, query parameters, and frontend state cannot select or
replace that identity. The signed access-token role is not an authorization source: downstream
code receives the current persisted role, so an old `ADMIN` claim cannot restore removed
privileges. `GET /api/auth/me` is the first product endpoint using this authentication dependency;
the reusable exact-role gate is now available for later protected USER and ADMIN routes.

`app.api.dependencies.require_role(required_role)` is that reusable gate. A route supplies a
server-owned `UserRole` enum member when declaring the dependency; strings, request bodies, query
parameters, frontend state, and the signed JWT role cannot select or elevate the required role.
It performs exact-role authorization against the persisted User returned by `require_auth` and
returns that same User for downstream ownership and audit decisions.

Authentication failures remain generic no-store `401 Authentication required.` responses. A valid
current User with the wrong role receives the separate generic no-store
`403 Insufficient permissions.` response without exposing either role. A database role change is
effective on the next protected request even while the access token still contains an older role.

## Admin seed CLI

Admin accounts cannot self-register and no public API accepts a role. After migrations are applied,
run the operational CLI from `apps/api` with the least-privilege `DATABASE_URL` configured:

```bash
# Recommended for an operator: hidden prompt plus confirmation.
python -m app.cli create-admin --email admin@vgu.edu.vn

# Recommended for non-interactive deployment: one password line on standard input.
printf '%s\n' "$ADMIN_SEED_PASSWORD" | python -m app.cli create-admin \
  --email admin@vgu.edu.vn --password-stdin
```

Command-line password values are rejected because they can appear in shell history and process
listings. Use the hidden prompt or `--password-stdin`. The password must contain at least 15
characters and at most 72 UTF-8 bytes. It is hashed with bcrypt cost 12; the CLI never logs it.

The command canonicalizes the email and creates exactly one active, email-verified `ADMIN` in a
single transaction. Duplicate addresses fail without changing, promoting, reactivating, or
resetting an existing account. Database failures are rolled back and reported without connection
details. Automatic `INITIAL_ADMIN_*` startup seeding is not implemented by AUTH-019 and the
application never creates an Admin during API startup.

## Current session

`GET /api/auth/me` restores browser session state through `require_auth`. It is a safe, read-only
endpoint and therefore does not require CSRF or mutate cookies/database state. Every success is
marked `Cache-Control: no-store` and returns exactly `id`, canonical `email`, current persisted
`role`, and `email_verified`.

The endpoint never returns JWTs, password/hash data, session identifiers, refresh state, CSRF data,
or profile fields. A missing profile does not prevent authentication: profile/readiness loading is
a separate later request. Missing, malformed, expired, or wrong-type access credentials and
inactive/deleted/missing Users retain the generic `401 Authentication required.` dependency
contract.

## Local Compose infrastructure

The repository-level `docker-compose.yml` runs PostgreSQL 17 with pgvector 0.8.6 and Redis 7.4.
Both publish only to loopback, use health checks and persist local data in named volumes. The full
stack additionally builds the API, leased email worker and Vite web server.

From `apps/api`, copy the template and set a unique local-only `POSTGRES_PASSWORD`:

```bash
cp .env.example .env
```

For host-based backend development, validate and start only the dependencies:

```bash
docker compose --env-file apps/api/.env config --quiet
docker compose --env-file apps/api/.env up -d --wait postgres redis
```

The image installs pgvector without mutating the database outside Alembic. Confirm that the
extension is available with:

```bash
docker compose --env-file apps/api/.env exec postgres \
  psql -U postgres -d vgu_buddy \
  -c "SELECT default_version FROM pg_available_extensions WHERE name = 'vector';"
```

Set `DATABASE_MIGRATION_URL` in the Alembic process to the local `postgres` URL, including
`sslmode=disable`, then apply the migrations:

```bash
python -m alembic -c pyproject.toml upgrade head
```

The baseline migration deliberately creates `vgu_buddy_runtime` without a source-controlled
password. Set one interactively so it does not enter shell history:

```bash
docker compose --env-file apps/api/.env exec postgres \
  psql -U postgres -d vgu_buddy -c "\password vgu_buddy_runtime"
```

Set `DATABASE_URL` in the FastAPI process to that local runtime-role URL, including
`sslmode=disable`. `GET /api/health/database` should then return `200 {"status":"ok"}` after a real
database round trip.

For full-stack Compose, configure sandbox email/Storage values and use internal database host
`postgres` in both database URLs. Set a unique `LOCAL_RUNTIME_DATABASE_PASSWORD` and use the same
value in the runtime URL; the post-migration setup container assigns it without placing it in argv.
From the repository root, first generate and trust the ignored local CA as documented in the root
README. Then run:

```bash
docker compose --env-file apps/api/.env config --quiet
docker compose --env-file apps/api/.env up --build -d --wait
```

This starts migration, API, the lightweight polling worker/scheduler and web app without a separate
queue framework. The browser entrypoint is `https://localhost:5173`; its same-origin `/api` proxy
preserves Secure cookies, exact CSRF/CORS origins, HTTPS verification links and WebSocket upgrades.
Run Compose from the repository root so its directory-derived `buddywebver2` project reuses the
existing named volumes. Stop services with `docker compose --env-file apps/api/.env down`; adding
`--volumes` permanently removes both local database and Redis data.

Run the schema boundary migration with:

```bash
python -m alembic -c pyproject.toml upgrade head
```

After applying migrations, verify that the live database matches SQLAlchemy metadata:

```bash
python -m alembic -c pyproject.toml check
```

The baseline creates the non-exposed `app_private` schema, the least-privilege runtime role, and
default revocations for `PUBLIC`, `anon`, `authenticated`, and `service_role`. The users migration
adds explicit object revocations and RLS as defense in depth. Future table migrations must preserve
the same private-schema, grant and policy boundary. Neither database value may use a `VITE_` prefix
or appear in frontend code.

`GET /api/health/live` checks only that the process can respond. `GET /api/health/database` retains
the focused SQL probe. `GET /api/health/ready` checks a real database round trip and Redis PING,
then reports fixed, sanitized configuration states for email and Storage. It returns 503 until all
four dependencies are ready and never returns endpoints, credentials or provider diagnostics.
`WSS /api/health/ws` is a fixed infrastructure probe: it accepts only an exact configured browser
Origin, sends one fixed liveness object and closes. It does not expose application data or replace
the authenticated chat endpoint owned by CHAT-003.

`REDIS_URL` and `REDIS_KEY_PREFIX` configure the shared async Redis boundary used by readiness and
future coordination. Local/test may use `redis://`; production accepts only `rediss://`. Both the
general and rate-limit key prefixes must include their environment, preventing local, staging/test
and production namespaces from sharing keys. Redis credentials remain server-only and must not
reuse any auth signing secret.

The declarative base and domain tables remain assigned to BE-006 and later domain tasks. Supabase
Auth is not used; FastAPI remains the application authentication authority.

## AUTH-020 rate limiting

Approved quotas are **USER 120/minute and ADMIN 60/minute**, not the historical reverse.
The SlowAPI adapter uses fixed 60-second windows starting on the first counted request.
Exactly N requests are allowed; request N+1 returns `429` with
`{"detail":"Too many requests. Please try again later."}`, integer `Retry-After` seconds,
`Cache-Control: no-store` and `Pragma: no-cache`. Rejected attempts do not extend the window.
Fixed windows can allow bursts at boundaries; these quotas are not a rolling-window guarantee.

The current scope is GET `/api/auth/csrf`, GET `/api/auth/me`, POST `/api/auth/register`,
POST `/api/auth/login`, POST `/api/auth/refresh`, and POST `/api/auth/logout` (including trailing-slash redirects).
All share a 120/minute transport-IP gate before body validation, CSRF, bcrypt and database work.
Successful credential authentication, current-user and refresh additionally share a per-user-ID
quota selected from the **current database role**, not JWT role claims, page URLs or input fields.
Other routes, docs and OPTIONS/preflight are untouched. Future protected routes must explicitly
join the middleware scope and call the identity check; there is no untested automatic coverage.
Password recovery does not exist yet and is not added by this task.

Five credential failures for one normalized login identifier within a fixed 15-minute failure
window start a separate 15-minute lockout **from the fifth failure**. The first five responses
remain generic 401; later attempts return the generic 429 before database access, even with the
correct password. Success before lockout clears accumulated failures; in-flight success cannot
clear an active lock. CSRF/shape/config/database errors do not count as credential failures.
Lockout applies identically to USER, ADMIN and unknown identifiers: otherwise a lockout response
would disclose Admin account existence. This necessarily permits targeted account denial of
service, as any account lockout does; a future recovery/unlock mechanism requires its own task.
Already-admitted concurrent attempts may finish; admission is not a credential-processing mutex.

### Server-only configuration and deployment gate

- Local/test: explicitly set `APP_ENV=local` or `test` and `RATE_LIMIT_STORAGE_URI=memory://`.
  Memory is single-process, resets on restart and is **not production-safe**.
- Production (the default): set `APP_ENV=production` and operator-provided
  `RATE_LIMIT_STORAGE_URI` to a **rediss://** URL with TLS and Redis credentials/ACLs.
  Do not paste credentials into source, shell history, logs, reports or frontend `VITE_*` variables.
- `RATE_LIMIT_KEY_PREFIX` defaults to `vgu-buddy:auth:v1`. All backend instances of one environment
  must share both Redis URL and prefix; separate environments must use separate storage/prefixes.
- Missing/invalid configuration or storage failure fails closed with sanitized 503. No silent
  memory fallback is permitted. Vercel environment markers explicitly forbid memory mode.
- Redis must support atomic increments/expiry and Lua scripts used by `limits`, retain counters
  for their TTL, and use a no-eviction policy with enough capacity. Redis resets/evictions lose
  counters; persistent/HA Redis operations are an operator responsibility. Backend workers may
  restart without losing counters because they share Redis; in-memory workers cannot.

The plan still deploys Vercel frontend with a separate FastAPI backend. Shared Redis is compatible
with horizontally scaled or serverless backend instances; a Vercel deployment is **not verified**
merely by passing local Redis tests. Final Redis URL, network/TLS access and actual ingress identity
must be configured and smoke-tested in that topology before release. No infrastructure is
provisioned and no production credential is generated by AUTH-020.

Only `request.client.host` is used. The limiter never reads arbitrary `Forwarded`,
`X-Forwarded-For`, `X-Real-IP` or Vercel-specific IP headers. Uvicorn may resolve proxy headers only
from an audited `FORWARDED_ALLOW_IPS` peer allowlist; do not use `*`, guess provider ranges or
assume the default loopback trust is appropriate. Verify both trusted-proxy and direct-untrusted
requests, multi-hop chains and absence of an ingress-bypass path on the deployed backend.
IPv6 textual equivalents and IPv4-mapped IPv6 normalize to one bucket. Distinct real IPs (including
IPv6 address rotation) can distribute anonymous traffic; the shared account/user-ID gates prevent
that bypass for one login identifier/authenticated account. Users behind one NAT share the IP gate.
Email keys are SHA-256 digests, not anonymized data; keep Redis private and do not log keys.

### Acceptance tests

`python -m pytest tests/test_rate_limits.py -q` checks enabled memory storage, exact role boundaries,
real included routers, window reset, isolation, spoofed headers, lockout and sanitized failure.
The full auth/backend suite remains enabled; test fixtures only isolate counters between tests.

For live checks, use **disposable** Redis/database instances only. Apply existing Alembic migrations
and provide the least-privilege runtime URL in `AUTH020_TEST_DATABASE_URL` and a local Redis URL in
`AUTH020_TEST_REDIS_URI`, then run `python -m pytest tests/test_rate_limits_live.py -q`.
These tests commit test accounts/sessions and must never target development or production data.
They check shared worker/restart state, concurrent atomic admission, account lockout, real database
registration/login/current-session/refresh and database health. Without these opt-in variables,
they explicitly skip rather than claiming live acceptance.
