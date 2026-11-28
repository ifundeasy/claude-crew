---
name: readme-writing
description: Write a project README that takes a new reader to a working result — purpose, verified quick start, usage, configuration, contributing, licence, and support. Use when creating a repo, when a README is outdated, or before open-sourcing a project.
---

# README writing

## Rules
- The README is the entry point, not the manual. Keep it to what a new reader needs to understand and run the project; link to the docs set for depth (`documentation-structure`).
- Lead with what the project does and for whom, in one or two sentences, before badges or installation.
- The quick start works on a clean machine: every prerequisite named with its version, every command exact, the expected output shown — verified by a real run, never from memory.
- Configuration is a table. Secret values never appear: name the variable and where its value comes from.
- The licence is stated by name and SPDX identifier and matches the LICENSE file. Never choose or change a licence; route that question to legal counsel.
- Every fact comes from the repository: manifest and lock files, entry points, CI configuration, task runner, example environment file, LICENSE.

## Sections
GitHub lists what a README typically covers: what the project does, why it is useful, how users can get started, where they can get help, and who maintains and contributes to it (docs.github.com, "About READMEs", accessed 2026-11-28).

| Section | Contains | Include |
|---|---|---|
| Title and summary | Name; what it does and for whom | Always |
| Why | The problem it solves; when not to use it | Always |
| Status | Maturity (experimental, stable, deprecated); supported versions | When not stable, or several versions are supported |
| Quick start | Prerequisites with versions; install; the smallest useful run; expected output | Always |
| Usage | Two or three common tasks with examples; links to how-to guides | Always |
| Configuration | Name, purpose, default, required, example placeholder | When configurable |
| Development | Build, test, and lint commands; project layout in a few lines | When others change the code |
| Documentation | Links to the docs set, API reference, architecture | When they exist |
| Contributing | How to propose a change; links to contribution guidelines and code of conduct | When contributions are accepted |
| Support and security | Where to ask, where to file issues, how to report a vulnerability privately | Always |
| Licence | Name, SPDX identifier, link to LICENSE | Always |
| Maintainers | Owning team or role | Always |

## Procedure
1. **Read the repository**: manifest and lock files, entry points, CI configuration, scripts, example environment file, LICENSE, existing docs. Note what each section is checked against.
2. **Draft** with [readme-template.md](readme-template.md). Delete sections that do not apply rather than leaving them empty.
3. **Clean-machine test.** Ask the orchestrator to run the quick start in a fresh container or virtual machine with only the stated prerequisites and return the transcript. Fix every missing prerequisite, missing step, and wrong output; record the run date.
4. **Links.** Use relative links for files in the repository; request link-check output.
5. **Edit** with `technical-editing`.
6. **Review** with a maintainer for accuracy and with someone new to the project for the quick start.

## Quality checklist
- [ ] The first two sentences say what the project does and for whom.
- [ ] The quick start passed on a clean machine; the run date is recorded.
- [ ] Every prerequisite has a version; every command has expected output.
- [ ] Configuration lists defaults and contains no secret values.
- [ ] The licence matches the LICENSE file; support and vulnerability-reporting routes are given.
- [ ] Depth lives in linked docs, not in the README.

## Pitfalls
- A quick start that works only on the author's machine because of a globally installed tool, a cached credential, or an unstated environment variable.
- Badges and project history before the reader learns what the project does.
- A README that copies the docs set and drifts from it.
