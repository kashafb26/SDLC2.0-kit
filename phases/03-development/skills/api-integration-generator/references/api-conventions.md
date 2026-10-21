# API Conventions (cross-skill)

Shared by `api-integration-generator` (consuming APIs) and `api-design` (publishing APIs), so what we publish and how we consume follow the same rules. Skills copy this file into their own `references/` to stay self-contained. When you change it here, update the copies.

Where a third-party API does things differently, the **provider's documented behaviour wins** for integrations, and the difference is recorded in the integration contract. These conventions apply to what *we* design and to how *our* code behaves.

## Errors
- Use the Problem Details format (RFC 9457) for our APIs: `type`, `title`, `status`, `detail`, `instance`, plus a stable machine-readable `code` and optional `errors[]` for field-level validation.
- Map provider errors to domain errors in one place. Never leak provider internals, stack traces or secrets to callers.
- Status codes:
  - `400` validation
  - `401` unauthenticated
  - `403` forbidden
  - `404` not found
  - `409` conflict
  - `422` semantic error, if used
  - `429` rate limited
  - `5xx` server or upstream errors

## Authentication and secrets
- Prefer OAuth2 (client credentials for service-to-service; authorisation code with PKCE for users) or scoped API keys.
- Secrets come from environment variables or a secrets manager, by name. Never put them in code, fixtures or logs.
- Key rotation: support two valid keys or secrets during rotation (old and new), with a documented cut-over.

## Rate limits
- Publish limits per client and key. Return `429` with `Retry-After`. Expose `RateLimit-Limit`, `RateLimit-Remaining` and `RateLimit-Reset` (IETF RateLimit headers), or the provider's equivalent.
- Clients back off on `429` and honour `Retry-After`.

## Idempotency and retries
- Mutating endpoints that may be retried accept an `Idempotency-Key` header. The server stores the result per key for a documented window.
- Clients retry only idempotent requests (or POSTs with an idempotency key), with exponential backoff, jitter and a capped number of attempts.
- Every outbound call has a timeout.

## Pagination
- Cursor-based (`cursor` or `next_cursor`, plus `limit` with a documented maximum) for lists that can grow. Offset only for small, stable lists.

## Webhooks
- Sign with HMAC-SHA256 over `timestamp + "." + rawBody`. Send the timestamp and signature in headers. The receiver verifies on the raw body with a constant-time compare, enforces a timestamp tolerance, and de-duplicates by event ID.
- Deliver at least once, with retries and backoff. Receivers must be idempotent and respond with `2xx` quickly.

## Versioning
- Additive changes are non-breaking. Breaking changes get a new major version (URL `/v2` or a header, decided per API), with a deprecation notice period and a `Deprecation` / `Sunset` header.

## Logging and privacy
- Log a request ID, operation, status and latency. Never log tokens, secrets or unnecessary personal data. Redact by default.
