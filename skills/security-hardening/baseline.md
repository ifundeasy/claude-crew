# Hardening baseline

Values verified on 2026-11-28. Re-check the sources before each review; cite the date you checked.

## HTTP response headers
Baseline values from the OWASP Secure Headers Project data files `ci/headers_add.json` and `ci/headers_remove.json` (github.com/OWASP/secure-headers-project, `last_update_utc` 2026-11-23; the repository is the project's stated source of truth). Notes from the OWASP HTTP Headers Cheat Sheet (cheatsheetseries.owasp.org).

| Header | Baseline value | Note |
|---|---|---|
| `Strict-Transport-Security` | `max-age=63072000; includeSubDomains` | Ramp up `max-age` in stages (300, 604800, 2592000 seconds), checking for breakage at each. Add `preload` only after meeting hstspreload.org requirements (`max-age` at least 31536000, `includeSubDomains`, `preload`, every subdomain on HTTPS); removal from the list takes months |
| `Content-Security-Policy` | Strict policy, see CSP below. Project default: `default-src 'self'; form-action 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'none'; upgrade-insecure-requests` | Deliver as a header |
| `X-Content-Type-Options` | `nosniff` | |
| `X-Frame-Options` | `deny` | Legacy fallback; CSP `frame-ancestors` is the primary control |
| `Referrer-Policy` | `no-referrer` | The cheat sheet allows `strict-origin-when-cross-origin` where referrers are needed; always set it explicitly |
| `Permissions-Policy` | Every feature the application does not use set to `()`, for example `camera=(), microphone=(), geolocation=()` | The project's value covers 32 features |
| `Cross-Origin-Opener-Policy` | `same-origin` | Can break pop-up sign-in flows that need `window.opener`; test first |
| `Cross-Origin-Embedder-Policy` | `require-corp` | Cross-origin resources must opt in with CORP or CORS; test in report-only first |
| `Cross-Origin-Resource-Policy` | `same-origin` | `same-site` (cheat sheet) when subdomains load the resource |
| `Cache-Control` | `no-store, max-age=0` | On responses carrying sensitive or per-user data |
| `Clear-Site-Data` | `"cache","cookies","storage"` | On logout |
| `X-Permitted-Cross-Domain-Policies` | `none` | |
| `X-DNS-Prefetch-Control` | `off` | |
| `Content-Type` | Explicit, with charset for HTML: `text/html; charset=UTF-8` | |

Remove: `Server` (or set a non-informative value), `X-Powered-By`, `X-AspNet-Version`, `X-AspNetMvc-Version`, `SourceMap`, tracing and proxy headers such as `X-B3-*` and `X-Envoy-*`, and the rest of the 88 names in `headers_remove.json`.

Do not use: `X-XSS-Protection` (omit it or send `0`), `Expect-CT`, `Public-Key-Pins`.

## Content Security Policy
OWASP Content Security Policy Cheat Sheet, accessed 2026-11-28.
- Strict CSP: nonce- or hash-based `script-src` with `'strict-dynamic'`, plus `object-src 'none'` and `base-uri 'none'`, for example `script-src 'nonce-{RANDOM}' 'strict-dynamic'; object-src 'none'; base-uri 'none'`. Generate the nonce per response in the template engine, never in middleware that stamps every script tag. Hashes break on any change to the script, whitespace included.
- Add `frame-ancestors 'none'` (or the allowed origins) and `form-action 'self'`.
- Never `'unsafe-inline'` or `'unsafe-eval'` for scripts. Host allow-list policies are often bypassable.
- Roll out with `Content-Security-Policy-Report-Only`, reporting to `report-to` plus the deprecated `report-uri` for older browsers; enforce when reports are clean.
- A `<meta>` CSP cannot carry `frame-ancestors`, `sandbox`, or reporting.

## Cookies and sessions
OWASP Session Management Cheat Sheet, accessed 2026-11-28.

| Attribute | Baseline | CWE when missing |
|---|---|---|
| `Secure` | Always | CWE-614 |
| `HttpOnly` | On session and authentication cookies | CWE-1004 |
| `SameSite` | `Strict` preferred, `Lax` acceptable; never `None` without `Secure` | CWE-1275 |
| `Domain` | Not set | |
| `Path` | As narrow as possible | |
| Prefix | `__Host-` for session cookies (requires `Secure`, no `Domain`, `Path=/`); `__Secure-` only when subdomains must share the cookie | |
| Lifetime | Non-persistent unless persistence is required; server-side idle and absolute timeouts (OWASP guidance: idle 2–5 minutes for high-value, 15–30 minutes for low-risk applications) | |

Session identifiers carry at least 64 bits of entropy and are renewed after every privilege change, login included (CWE-384).

## TLS
TLSRef Server-Side TLS guidelines version 6.0 (docs.tlsref.org, accessed 2026-11-28). Mozilla's Server Side TLS page states that its public guidelines moved there, maintained by a community working group (wiki.mozilla.org/Security/Server_Side_TLS, accessed 2026-11-28).

| Profile | Protocols and suites | Certificate | Use |
|---|---|---|---|
| Intermediate (recommended) | TLS 1.2 and 1.3; TLS 1.2 limited to ECDHE suites with AES-GCM or ChaCha20-Poly1305; DHE groups of 2048 bits (`ffdhe2048`) | ECDSA P-256 (recommended) or RSA 2048; lifespan 90 days recommended, at most 366 | Almost all services |
| Modern | TLS 1.3 only | ECDSA P-256; 90 days | Services whose clients all support TLS 1.3 |

Version 6.0 removed the Old profile: legacy clients need a documented exception. Generate server configuration for the exact server and version with configurator.tlsref.org. Internal service-to-service calls verify certificates too (CWE-295); cleartext transmission of sensitive data is CWE-319.

## CORS
- Allow-list exact origins. Never reflect the request's `Origin` or accept `null`; send `Vary: Origin` when the allowed origin is chosen per request.
- With credentials, browsers refuse `*` in `Access-Control-Allow-Origin`, `-Allow-Headers`, `-Allow-Methods`, and `-Expose-Headers` (MDN, "Cross-Origin Resource Sharing", accessed 2026-11-28). The exploitable pattern is an echoed origin with `Access-Control-Allow-Credentials: true` (CWE-942).
- `*` without credentials only for public, non-personalised resources.

## Rate limits and resource limits
OWASP API Security Top 10 2023, API4:2023 Unrestricted Resource Consumption (api-security.owasp.org, accessed 2026-11-28).
- Limits per identity and per source on login, password reset, one-time codes, sign-up, search, export, and every call that costs money downstream; HTTP 429 with `Retry-After` (CWE-307, CWE-770).
- Caps on body, upload, page, and batch size; timeouts on every outbound call; bounded regular expressions (CWE-1333).

## Errors and framework settings
| Check | Evidence |
|---|---|
| Debug and developer error pages off in production; clients get a generic error with a correlation ID (CWE-209) | Per-environment configuration. Django: never enable `DEBUG` in production; run `manage.py check --deploy` against the production settings (Django 6.1 deployment checklist, accessed 2026-11-28) |
| Management and diagnostics endpoints not public | Spring Boot 4.2 exposes only `health` over HTTP by default; review `management.endpoints.web.exposure.include` and how exposed endpoints are secured (docs.spring.io, accessed 2026-11-28) |
| Allowed hosts set; the `Host` header is not trusted for links or redirects | Framework or proxy configuration |
| No default credentials, sample applications, or test routes (CWE-1392) | Route list, deployment manifest |
| No directory listing; `.git`, backups, and source maps not served | Web server and CDN configuration |

## Container and orchestration
Do not restate these baselines; check against the owning skill:
- Images: numeric non-root user, base pinned by tag and digest, no secrets in layers, build arguments, or environment, scanned with an SBOM — `container-build`.
- Workloads: Pod Security Standards Restricted, default-deny network policies, service-account token automount off, images by digest, no secrets in manifests — `kubernetes-manifests`.
