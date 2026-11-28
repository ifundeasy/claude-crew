# Rule specification template

Keep the specification next to the rule files (for example `detections/<rule-id>/spec.yml`). Replace every `<…>`; the example values describe LSASS memory access and are illustrative only.

## Specification

```yaml
id: <UUID v4; stable for the life of the rule, equals the Sigma id>
title: <Title Case, what is detected>          # Suspicious LSASS Memory Access
version: 1.0.0                                  # major: what fires; minor: coverage or exclusion; patch: metadata
status: experimental                           # experimental | test | stable | deprecated
owner: <team or role, never a person>
created: YYYY-MM-DD
modified: YYYY-MM-DD
next_review: YYYY-MM-DD
intent: >
  Detects <behaviour> by <actor> to <attacker goal>, on <platforms>.
attack:
  version: "20.1"                               # ATT&CK release used for every ID below
  tactics: [TA0006]
  techniques: [T1003.001]                       # LSASS Memory
  detection_strategy: DET0363                   # optional, where the rule implements one
data_source:
  log_source: <product / service / category>    # windows / sysmon / process_access
  data_components: [<DC####>]
  required_fields: [<field>, <field>]
  max_ingestion_delay: <measured, e.g. 4m>
  retention: <days>
logic:
  sigma: rule.yml                               # or "n/a: <reason>" with pseudologic below
  platform: [<platform-file>]
  pseudologic: <only where Sigma does not fit>
  schedule: <S>
  lookback: <L ≥ S + max_ingestion_delay>
  dedup_key: [rule_id, <primary entity field>]
tunables:                                       # exclusions and thresholds, each with its declared source
  - name: <ApprovedBackupAgents>
    source: <inventory or infrastructure file, never past activity>
severity:
  impact: {score: <1-3>, reason: <one line>}
  confidence: {score: <1-3>, reason: <one line>}
  base: <Critical | High | Medium | Low | Informational>   # from I + C
  raise_only_modifiers:
    - when: <target in tier-0 inventory>
      raise: 1
false_positives:
  - <specific benign source and how to tell it apart>   # or Unknown / Unlikely
noise_budget:
  max_alerts_per_7_days: <n>
  max_false_positive_share: <percent>
response:
  runbook: <link>
  routing_key: <severity route or team>
tests: tests/                                   # see layout below
related:
  - {id: <UUID>, type: derived | obsolete | merged | renamed | similar}
changelog:
  - {version: 1.0.0, date: YYYY-MM-DD, change: <summary>, review: <change-security-review record>}
```

## Sigma rule

```yaml
title: Suspicious LSASS Memory Access
id: <same UUID as the specification>
status: experimental
description: Detects <behaviour>, see specification <rule-id>.
references:
    - <public reference; permalink for git platforms>
author: <team>
date: YYYY-MM-DD
tags:
    - attack.credential-access
    - attack.t1003.001
logsource:
    category: process_access
    product: windows
detection:
    selection:
        TargetImage|endswith: '\lsass.exe'
        GrantedAccess|contains: <access mask>
    filter_main_inventory:
        SourceImage: <values generated from the declared inventory, never from past activity>
    condition: selection and not 1 of filter_main_*
falsepositives:
    - <specific benign source>
level: <base severity, lowercase>
```

## Test layout

```text
tests/
  positive/   tp_<procedure>_<platform>.json      # must fire, expected severity and entity in the name or a sidecar
  negative/   fp_<benign-source>.json             # must not fire
  edge/       edge_<variation>.json               # case, encoding, null field, threshold ± 1, window boundary, late event
  severity/   sev_<modifier>.json                 # modifier raises exactly one level
  expected.yml                                    # per fixture: fires, severity, entity fields, dedup key
```

Fixtures are synthetic or masked events with fixed timestamps; record the command that runs them against the platform form and the tool versions.
