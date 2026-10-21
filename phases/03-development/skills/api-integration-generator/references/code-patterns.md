# Code Patterns (adapt to the project's language and conventions)

These are patterns, not templates. Write them in the project's style: naming, module layout, error types, HTTP client and test runner. Short sketches are given for TypeScript and Python; follow the same intent elsewhere.

## Client call: timeout, idempotent retry, mapped errors

- Every request has a timeout, e.g. `AbortSignal.timeout(ms)`, or `httpx` / `requests` `timeout=`.
- Retry with exponential backoff and jitter **only** for idempotent requests: GET, HEAD, PUT, DELETE, or POST with an idempotency key. Retry only on network errors, 429 and 5xx. Honour `Retry-After`. Cap the number of attempts.
- Map provider errors to the contract's `ERR-` domain errors. Keep the status and the provider's code, never the secret headers.

```ts
// sketch
async function request<T>(op: Op, init: RequestInit & { idempotent: boolean }): Promise<T> {
  for (let attempt = 1; ; attempt++) {
    const res = await fetch(url, { ...init, signal: AbortSignal.timeout(TIMEOUT_MS) }).catch(toNetworkError)
    if (res.ok) return parse<T>(res)
    if (!init.idempotent || !isRetryable(res) || attempt >= MAX_ATTEMPTS) throw toDomainError(res) // ERR-xx
    await sleep(backoff(attempt, res.headers.get('retry-after')))
  }
}
```

## OAuth2 client credentials

- Cache the token until `expires_in` minus a safety margin (e.g. 60 s), and share one in-flight refresh between concurrent callers.
- On 401, refresh once and retry once. Then fail.
- Never log the token or the client secret.

## Webhook handler

Do these in order:
1. **Raw body:** read the raw bytes. Don't use a parsed JSON body for verification.
2. **Signature:** recompute it as documented (e.g. HMAC-SHA256 over `timestamp + "." + rawBody`) and compare in constant time (`crypto.timingSafeEqual` or `hmac.compare_digest`). Reject a missing or malformed header.
3. **Timestamp:** reject events older than the tolerance (from the source, or `U-xx`).
4. **Idempotency:** if the event ID was already processed, return 2xx without reprocessing.
5. **Respond quickly:** acknowledge (2xx), and process asynchronously or after a quick enqueue, as the project allows.
6. **Log the outcome:** event ID, type and result only, never the payload's personal data.

```py
# sketch
def verify(raw: bytes, header: str, secret: str, now: int, tolerance: int) -> bool:
    ts, sig = parse_header(header)                      # per source; reject if malformed
    if abs(now - ts) > tolerance: return False
    expected = hmac.new(secret.encode(), f"{ts}.".encode() + raw, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, sig)
```

## Tests (mocked, no network)

- Use the project's mocking approach: `msw`/`nock`/`vi.fn(fetch)` for JS and TS, `respx`/`responses`/`unittest.mock` for Python.
- Per `EP-`: the success path, each mapped `ERR-`, a timeout, and retry behaviour (retries on idempotent calls, **no retry** on non-idempotent ones).
- Auth: token caching, and refresh on 401.
- Per `WH-`: a valid signature, an invalid signature, a stale timestamp, a duplicate event, and a raw body with changed whitespace that must fail.
- Fixtures: synthetic data only. No real tokens or personal data.
