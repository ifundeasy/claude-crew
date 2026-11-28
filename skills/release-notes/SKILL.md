---
name: release-notes
description: Write release notes and changelog entries from merged changes in a version range — grouped by audience and Keep a Changelog category, breaking changes and migrations first. Use when shipping or tagging a release or documenting changes for users.
---

# Release notes

## Rules
- Build from the actual change list for the version range: merged pull requests, commits, and tracker items. List nothing that did not ship; omit no user-facing change that did.
- Lead with user impact in plain language; put technical detail in a separate operator or developer section.
- Breaking changes come first and cannot be missed; each has migration steps.
- Semantic versioning where the product uses it: MAJOR for breaking changes, MINOR for new features, PATCH for fixes.
- Absolute dates; link issues and pull requests where the audience can open them.
- Security fixes are described without exploit detail until disclosure is complete. No internal-only or sensitive information.

## Procedure
1. **Obtain the change list** for `<previous version>..<new version>` (request the version-control or tracker output from the orchestrator if you have no shell).
2. **Classify** each change: Added, Changed, Deprecated, Removed, Fixed, Security. Mark breaking changes.
3. **Split by audience:** user-facing, operator-facing (configuration, migrations, compatibility), developer-facing (API, SDK).
4. **Write each entry:** what changed, why it matters, and any action needed.
5. **Breaking changes and deprecations:** migration steps and timelines.
6. **Known issues** and their workarounds.
7. **Upgrade and rollback notes:** required migrations, configuration changes, compatibility matrix, how to roll back. State the rollback floor from `release-planning`; flag a roll-forward-only release.
8. **Review** with engineering for accuracy and with support for clarity.

## Template
```markdown
# <Product> <version> — YYYY-MM-DD

## Highlights
- <the one to three changes users care about most, with their benefit>

## Breaking changes
- <change> — <who is affected> — Migration: <steps>

## Added
- <entry> (#<issue or PR>)

## Changed
## Deprecated
- <item> — removal planned in <version or date> — use <replacement>

## Removed
## Fixed
## Security
- <issue class fixed, without exploit detail>

## Known issues
- <issue> — workaround: <…>

## Upgrade and rollback notes (operators)
- <migrations, configuration changes, compatibility, rollback steps>
```

## Quality checklist
- [ ] Built from the real change list for the exact range.
- [ ] Breaking changes are first, each with migration steps.
- [ ] Entries state user impact, not just code changes.
- [ ] The version number follows the versioning scheme.
- [ ] No sensitive or exploit-enabling detail.

## Pitfalls
- Commit messages pasted as release notes.
- A breaking change buried under "Changed".
- Notes written from the plan instead of what actually shipped.
