# Runbook template

Copy into the runbook's home and replace every `<…>`. Delete the alert block for task runbooks.

````markdown
---
title: <Verb + object, or the exact alert name>
type: runbook
owner: <team or role>
content_class: operational
last_tested: YYYY-MM-DD            # date of the last end-to-end run
tested_in: <environment>            # for example staging
last_reviewed: YYYY-MM-DD
status: current
---

# <Title>

**Purpose:** <what this achieves, in one sentence>
**Use when:** <trigger>. **Do not use when:** <condition; link the right runbook>
**Impact:** <user impact while running> · **Risk class:** <low / medium / high> · **Duration:** <minutes>

## Alert (alert runbooks only)
- **Meaning:** <what condition fired, threshold, window>
- **Likely causes:** 1. <most frequent> 2. <…>
- **First checks (read-only):** <three checks with commands>

## Preconditions
- [ ] Access: <role or group>; secret `<name>` in <secret store path> — never paste its value
- [ ] Tools: <tool> <version>
- [ ] Approval or change ticket: <link>
- [ ] Backup or snapshot taken: <how to confirm>
- [ ] Informed before starting: <channel or role>

Placeholders: `<CLUSTER_NAME>` = <what it is and where to find it>

## Steps

### 1. <Action> (read-only | state-changing)
```bash
<exact command>
```
Expected output:
```text
<captured output, trimmed>
```
Verify: <check and the exact success result>. If it fails: <go to step N / roll back / escalate>.

### 2. <Action> (state-changing)
…
Rollback for this step: <command and its verification>

**Point of no return:** after step <N>. Before passing it, confirm: <conditions>.

## Decision points
- If <observation>, go to step <N>; otherwise continue.

## Rollback
1. <reverse of the last state-changing step, with verification>

## Final verification
- <check, dashboard, or query> shows <expected state>

## Escalation
| When | To (role or rota) | Channel | Include |
|---|---|---|---|
| <time box exceeded / verification failed / risk of data loss> | <role> | <channel name> | <what was done, outputs, current state> |

## Related
- Postmortems: <links> · Related runbooks: <links> · Dashboards: <links>
````
