---
name: secure-coding
description: Write code that resists common attacks (OWASP Top 10) — server-side authorisation, input validation, output encoding, parameterised queries, secrets, crypto, and security tests. Use when code handles untrusted input, auth, secrets, files, or queries.
---

# Secure coding

## Rules
- Code that sends data to a language model or acts on its output: also apply `llm-security`.
- Treat everything that crosses a trust boundary as untrusted: request data, headers, cookies, uploaded files, queue messages, webhook payloads, third-party responses, and stored data that users wrote.
- Deny by default and fail closed: when authentication, authorisation, or validation errors, refuse the operation.
- Use the framework's and standard library's security features. Never hand-roll cryptography, session management, or sanitisers.
- Never put secret values in code, committed configuration, logs, error messages, URLs, or test fixtures.
- Secret stores, runtime injection, rotation, and leak response: `secrets-management`.
- Reference edition: OWASP Top 10:2025, verified live on 2026-11-28 at https://top10.owasp.org/2025/ — re-check the edition when it matters. For detailed requirements use OWASP ASVS 5.0.0 (released 2025-05-30, https://asvs.owasp.org/) and the OWASP Cheat Sheet Series.
- This skill is the implementer's baseline, not a security review. Flag changes to authentication, authorisation models, cryptography, secrets handling, file upload, or new external exposure for security review (`secure-code-review`) through the orchestrator.

## Controls
| Area | Do | Never |
|---|---|---|
| Authorisation | Check on the server for every request and every object (owner, tenant), in one central place; default deny; re-check before state changes | Rely on hidden UI, unguessable IDs, or client-supplied roles |
| Input validation | Validate type, length, range, format, and allowed values with an allow-list schema at the boundary; reject rather than repair; cap request, file, and collection sizes | Rely on block-lists or client-side validation alone |
| Output encoding | Encode for the output context (HTML body, attribute, JavaScript, URL, CSS) with the template engine's auto-escaping; set the content type explicitly | Concatenate untrusted data into markup or scripts |
| Queries | Parameterised queries or bound ORM parameters; allow-list dynamic identifiers such as sort columns | Build SQL, NoSQL, LDAP, or XPath queries from strings |
| OS commands | Avoid the shell; pass an argument array; allow-list arguments | Pass untrusted input to a shell, `eval`, or dynamic code execution |
| Authentication and sessions | Framework authentication; `Secure`, `HttpOnly`, `SameSite` cookies; new session ID at login; throttling of guessing; passwords hashed with Argon2id (scrypt as fallback, bcrypt for legacy only, PBKDF2 where FIPS-140 is required — OWASP Password Storage Cheat Sheet, checked 2026-11-28); CSRF protection for cookie-authenticated state changes | Store passwords reversibly; put tokens in URLs |
| Secrets | Read at runtime from the secret store or injected environment; placeholders in examples and tests; report suspected exposure for rotation | Commit, log, print, or echo secret values |
| Cryptography | Vetted library; authenticated encryption (AES-GCM, ChaCha20-Poly1305); TLS with certificate verification on; a cryptographically secure generator for tokens; keys from a key management service | Custom algorithms, ECB mode, MD5 or SHA-1 for security, general-purpose random generators for tokens |
| Deserialisation | Data-only formats (JSON) validated by a schema; type allow-lists | Native object deserialisation of untrusted data (for example `pickle`, Java serialisation, unsafe YAML loaders) |
| XML | Disable external entities and DTD processing | Default parser settings on untrusted XML |
| Files and paths | Server-generated names; resolve the canonical path and verify it stays under the base directory; check size and type by content; store uploads outside the web root | Use client file names or unresolved relative paths |
| Outbound requests | Allow-list schemes and hosts; resolve DNS and block private, loopback, link-local, and cloud metadata addresses after resolution; re-validate every redirect; set timeouts and size limits | Fetch arbitrary user-supplied URLs |
| Errors | Generic client message with a correlation ID; full detail in server logs; handle every error path; roll back partial work; release resources | Stack traces, queries, or internal paths in responses; empty catch blocks |
| Dependencies | Exact pins with a lockfile; known-vulnerability scan; new ones only after `dependency-evaluation` | Floating versions, unmaintained packages, piping downloads into a shell |
| Configuration | Secure defaults; debug and admin endpoints off in production; least-privilege service accounts; CORS allow-list | Default credentials; `*` CORS with credentials |
| Security logging | Log authentication events, authorisation and validation failures, and admin actions with who, what, when, and correlation ID; neutralise control characters in logged input | Log passwords, tokens, keys, full card numbers, or personal data beyond need |

## OWASP Top 10:2025 mapping
| ID | Category | Controls above |
|---|---|---|
| A01:2025 | Broken Access Control (includes SSRF, CSRF, path traversal) | Authorisation; outbound requests; files and paths; CSRF under authentication and sessions |
| A02:2025 | Security Misconfiguration (includes XXE, permissive CORS) | Configuration; XML |
| A03:2025 | Software Supply Chain Failures | Dependencies |
| A04:2025 | Cryptographic Failures | Cryptography; secrets |
| A05:2025 | Injection (SQL, OS command, XSS, code) | Queries; OS commands; output encoding; input validation |
| A06:2025 | Insecure Design | Rules; escalate design flaws to the tech lead |
| A07:2025 | Authentication Failures | Authentication and sessions |
| A08:2025 | Software or Data Integrity Failures (includes unsafe deserialisation) | Deserialisation; dependencies |
| A09:2025 | Security Logging and Alerting Failures (includes sensitive data and injection in logs) | Security logging |
| A10:2025 | Mishandling of Exceptional Conditions (includes failing open, leaky errors) | Errors; fail closed |

## Procedure
1. **Boundaries.** List the trust boundaries the change touches: entry points, data stores, outbound calls, files, identities, tenants.
2. **Controls.** Apply each matching row of the controls table; note which ones in the output.
3. **Security tests.** Cover the failure paths: unauthenticated, another user's or tenant's object ID, invalid and oversized input, injection payloads, `../` paths, requests to internal addresses, error responses free of internals.
4. **Scan the diff** for secret-like strings and dangerous calls: shell execution, dynamic evaluation, string-built queries, native deserialisation, disabled certificate verification.
5. **Run the project's security tooling** if configured (static analysis, dependency scan, secret scan) in check mode; record tool, version, and result.
6. **Flag** anything that needs security review or could not be fully mitigated, with options and one Recommendation.

## Output
| Boundary or entry point | Threat | Control applied | Test | OWASP ID |
|---|---|---|---|---|

## Quality checklist
- [ ] Every new or changed entry point checks authorisation on the server, including object ownership or tenant.
- [ ] All external input is validated against an allow-list with size limits.
- [ ] No query, command, or markup is built from untrusted strings.
- [ ] No secret values in code, tests, logs, or errors.
- [ ] Security failure paths have tests.
- [ ] Changes that need security review are flagged.

## Pitfalls
- Checking authorisation on the list endpoint but not on fetch by ID, update, export, or bulk operations.
- Validating the URL host before DNS resolution or redirects, leaving SSRF open.
- Logging whole request bodies or headers, leaking tokens and personal data.
