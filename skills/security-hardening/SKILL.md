---
name: security-hardening
description: Define or check app and platform hardening baselines — security headers, strict CSP, cookies, TLS, CORS, rate limits, framework settings — with scored gaps and config diffs. Use before exposing an app or API, or reviewing proxy, CDN, or TLS settings.
---

# Security hardening

## Rules
- Verify the guidance live before each review: the OWASP Secure Headers Project data files, the OWASP cheat sheets, and the TLSRef guidelines version. [baseline.md](baseline.md) holds the values checked on 2026-11-28 with their sources; record the date you checked.
- Configuration first: read the code and configuration that set each control (framework, web server, reverse proxy, ingress, CDN, load balancer). Then observe responses only at URLs the orchestrator names, with plain `GET` or `HEAD` requests.
- No active scanning without approval: TLS scanners, crawlers, and header fuzzers against any deployed host need the orchestrator's approval for a named host and time, under `pentest-scoping`; never against third-party hosts. Adversarial testing belongs to the offensive security engineer within an authorised scope.
- `Set-Cookie` values in captured responses are session tokens: mask them before reading or saving.
- Score each gap with [severity-scale.md](../security-architecture-review/severity-scale.md). A missing layer with no exploit path on its own is I = 1; a directly exploitable gap (credentialed CORS reflection, session cookie sent over cleartext) scores its real impact.
- Fix each control once, at the layer that owns it, as a configuration diff for the owning engineer. Exceptions carry a reason, scope, owner, and expiry, accepted by the risk owner.
- Container and orchestration baselines live in `container-build` and `kubernetes-manifests`; check against them, do not restate them.

## Areas
| Area | Baseline | Typical evidence |
|---|---|---|
| Response headers | [baseline.md](baseline.md#http-response-headers): add, remove, do not use | Framework middleware, proxy or CDN rules, captured headers |
| Content Security Policy | Strict nonce or hash policy, `object-src 'none'`, `base-uri 'none'`, `frame-ancestors`, report-only first | Template engine nonce handling, policy header, violation reports |
| Cookies and sessions | `Secure`, `HttpOnly`, `SameSite`, `__Host-` prefix, timeouts, renewal on privilege change | Session configuration, `Set-Cookie` attributes |
| TLS | TLSRef Intermediate (or Modern), certificate type and lifespan, HSTS, verification on internal calls | Server or ingress TLS configuration, certificate inventory |
| CORS | Exact origin allow-list, no reflection, `Vary: Origin` | CORS middleware or gateway configuration |
| Rate and resource limits | Per-identity and per-source limits, 429 with `Retry-After`, size caps, timeouts | Gateway or middleware configuration, framework limits |
| Errors and framework settings | Debug off, generic errors with correlation ID, management endpoints not public, allowed hosts, no defaults or samples | Per-environment settings, route list, framework deployment check |
| Containers and workloads | `container-build`, `kubernetes-manifests` | Dockerfiles, image metadata, manifests, charts |

For ASVS-based requirements, the matching OWASP ASVS 5.0.0 chapters are V3 Web Frontend Security, V7 Session Management, V12 Secure Communication, and V13 Configuration (`security-requirements`).

## Procedure
1. **Scope.** Applications, APIs, and environments; the URLs the orchestrator names; the layers that set each control; the ASVS level per component if one is set.
2. **Sources.** Re-check the baseline sources live; note any value that changed since [baseline.md](baseline.md) and use the current one.
3. **Configuration.** Read the settings for every area and note where each control is set, or that it is not.
4. **Observation.** For named URLs: `curl -sS -o /dev/null -D - <url> | sed -E 's/^(set-cookie:[[:space:]]*[^=]+=)[^;]*/\1<masked>/I'`; save to `.cache/<YYYYMMDD>_<topic>/` with the date. Check the login, logout, API, static, and error responses, not only the home page.
5. **Compare** each control with the baseline: expected, observed, gap.
6. **Score** each gap: R, I, severity, with reasons.
7. **Fix.** A configuration diff per gap at the owning layer, with a rollout path for controls that can break pages: CSP and COEP in report-only first, HSTS `max-age` ramped in stages, `preload` only by the domain owner's decision.
8. **Hand over** through the orchestrator: application settings to the owning engineer; proxy, ingress, image, and manifest changes to the devops platform engineer; exceptions to the risk owner; re-check after the fix is deployed.

## Output
| Area | Control | Baseline (source, date) | Observed (evidence) | Gap | R, I → severity | Fix (diff or setting) | Layer and owner |
|---|---|---|---|---|---|---|---|

Then: URLs and responses observed with dates; areas not applicable or Not assessed with reasons; exceptions with reason, scope, owner, and expiry; rollout notes for breaking controls.

## Quality checklist
- [ ] Baseline sources were re-checked live and their dates recorded.
- [ ] Every area is assessed from configuration, observed where a URL was named, or marked not applicable or Not assessed with a reason.
- [ ] Every gap has R and I with reasons, a severity from the scale, and a diff at the owning layer.
- [ ] No cookie value, token, or secret appears in captured output, reports, or memory.
- [ ] Breaking controls have a staged rollout; container and workload checks point to their owning skills.

## Pitfalls
- Checking headers on the home page only, while API, error, and redirect responses lack them.
- Shipping CSP with `'unsafe-inline'` to make it pass, which removes most of its protection against XSS.
- Adding HSTS `preload` before every subdomain serves HTTPS; removal from browser lists takes months.
