---
name: secret-scanning
description: Detect leaked secrets in repos, git history, CI logs, and images, rotate every true positive first, and prevent recurrence. Use when auditing for leaked credentials, a secret alert fires, or before going public. Documents use `sensitive-data-scan`.
---

# Secret scanning

## Rules
- Never print, copy, or store a secret value. Run scanners in redacting mode (`gitleaks … --redact`); request hosted alerts with values hidden (GitHub `hide_secret=true`); write any non-redacting output to `.cache/<YYYYMMDD>_<topic>/`, read it only through a `jq` projection to location, rule, and commit, then delete the raw file. Mask as `sensitive-data-scan` does: public type prefix and length at most, never a hash.
- Never verify a credential by using it: no login, API call, or scanner verification mode. TruffleHog verifies by calling the provider's API (for example AWS `GetCallerIdentity`), so run it with `--no-verification`; Betterleaks contacts providers only with `--validate` (READMEs, accessed 2026-11-28). The secret owner checks liveness, or the platform's validity check does with approval.
- A true positive is compromised whatever the repository's visibility, the branch, or the commit's age: Critical under the fixed override in [severity-scale.md](../security-architecture-review/severity-scale.md). Order: rotate, assess, clean, prevent.
- Scope: repositories, history, CI logs and artifacts, images, and build artifacts. Documents, reports, slides, and exports go to `sensitive-data-scan`.
- Allow-list entries (`.gitleaksignore` fingerprints `commit:file:rule:line`, inline `gitleaks:allow`, scanner baselines) are only for triaged false positives and inert test fixtures, each recorded with reason, scope, owner, and expiry. A baseline of known findings keeps them open.
- Use the scanners already installed; installing needs approval. Gitleaks is feature complete and receives security patches only; its authors now maintain Betterleaks (github.com/gitleaks/gitleaks, accessed 2026-11-28).

## Surfaces
| Surface | What | How (examples) |
|---|---|---|
| Working tree | Tracked, untracked, and ignored local files | `gitleaks dir --redact -v <path>` |
| Git history | Every branch, tag, and ref, not only `HEAD` | `gitleaks git --redact -v --log-opts="--all" <repo>` |
| Hosted repository | GitHub secret scanning covers history on all branches plus issues, pull requests, discussions, and wikis (docs.github.com, accessed 2026-11-28) | The alerts API with values hidden (command below); the response contains the literal secret unless `hide_secret=true` |
| CI logs and artifacts | Job logs, uploaded artifacts, caches, test reports | Download with approval into `.cache/`, then `gitleaks dir --redact` |
| Container images | Every layer and the image configuration | `trivy image --scanners secret <image>@<digest>` (masks matches); never print `docker history --no-trunc` or the configuration's environment, which show values |
| Build artifacts | Packages, bundles, source maps, mobile bundles, chart packages | `gitleaks dir --redact` on the unpacked artifact |

```bash
gh api "repos/<owner>/<repo>/secret-scanning/alerts?state=open&hide_secret=true" --paginate \
  --jq '.[] | {number, secret_type, validity, created_at, html_url}'
```

Infrastructure state and saved plans hold secrets by design: report them as sensitive locations (`secrets-management`), never as scan output.

## Triage
| Outcome | Meaning | Record |
|---|---|---|
| True positive | A real credential, active or revoked | Critical finding; leak response. A revoked one still needs the owner's confirmation and prevention |
| False positive | Placeholder, documented example (`AKIA…EXAMPLE`), inert test fixture, hash, public key | The reason; an allow-list entry with reason, scope, owner, and expiry |
| Undetermined | Cannot tell from location and context | Critical until the owner confirms |

## Leak response
1. **Rotate.** The secret owner revokes or rotates through `secrets-management` (rotation and leak response). Done only when consumers use the new version and the old one is revoked.
2. **Assess.** Exposure window from the first commit, log line, or image push to revocation; who could read it (visibility, forks, clones, CI log retention, image pulls, artifact downloads); the provider's access logs for use since exposure. Report it through the orchestrator as a potential security incident.
3. **Clean, by approved plan.** Remove the secret from the working tree in a normal commit. Rewrite history only if still needed after rotation (rotation can make it unnecessary — docs.github.com, "Removing sensitive data from a repository", accessed 2026-11-28). The plan names: refs and files; pre-conditions (rotation confirmed, open pull requests merged or closed, branch-protection change approved); a dry run (`git-filter-repo --dry-run`); the command, `git-filter-repo` 2.47 or later with `--sensitive-data-removal` and `--invert-paths --path <file>` or `--replace-text <expressions file>`; the force-push of the mirror; the GitHub Support request for cached views and pull-request refs; re-clone or rebase instructions for collaborators; fork owners to contact; CI logs to delete; images to rebuild and old digests to remove. The expressions file and any mirror backup contain the value: the secret owner creates, holds, and destroys them, never an agent. Side effects: every commit SHA from the first affected commit changes, signatures are removed, and an old clone pushed again restores the data. The orchestrator executes the plan.
4. **Prevent.** Pre-commit hook and CI diff scan with the same rules, push protection, ignore rules for the file class, and the secret read from its store (`secrets-management`); the CI stage per `ci-cd-pipeline`.

## Procedure
1. **Scope.** Repositories and refs, CI systems and log retention, images by digest, artifacts, revision, and the data rules; confirm deliverables are routed to `sensitive-data-scan`.
2. **Tools.** Check which scanners are installed (`command -v`) and their versions; use the project's scanner configuration; record both.
3. **Scan** every surface in scope with redaction; record NOT RUN with what unblocks it for any surface you cannot reach.
4. **Triage** every hit with the table.
5. **Respond** to each true positive and undetermined hit with the leak response, routed through the orchestrator to the secret owner.
6. **Prevent.** Propose the pre-commit, CI, and push-protection changes as precise instructions for the devops platform engineer.
7. **Re-scan** after rotation and clean-up with the same tools and rules; record the result.

## Output
**Verdict:** CLEAN (every surface scanned, no true positive or undetermined hit) | FINDINGS (<n> true positive, <n> undetermined) · Scope and revision · Tools and versions · Date: YYYY-MM-DD

| # | Surface | Location (`path:line`, commit, layer, job) | Rule and type | Mask | First seen | Triage | Exposure | Owner (role) | Rotate / clean / prevent status |
|---|---|---|---|---|---|---|---|---|---|

Then: coverage per surface (scanned, NOT RUN with reason); false positives and allow-list entries (location, reason, owner, expiry); the clean-up plan, if any; prevention gaps.

## Quality checklist
- [ ] Every surface in scope was scanned, including full history, or is NOT RUN with what unblocks it.
- [ ] No value, partial value, or hash of a value appears in the report, messages, memory, or scratch files.
- [ ] No credential was tested by using it.
- [ ] Every true positive and undetermined hit is routed for rotation before any history rewrite.
- [ ] Every allow-list entry has a reason, scope, owner, and expiry.
- [ ] The re-scan after the fix is recorded.

## Pitfalls
- Rewriting history before rotating, leaving a live credential in every clone, fork, and cached view.
- Scanning only `HEAD`: a secret deleted in a later commit is still in history and every clone.
- The scan report becoming the second leak: unredacted scanner output pasted into a ticket, chat, or memory.
