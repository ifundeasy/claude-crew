# Resilience experiment template

Keep each experiment next to the service's reliability documents (for example `reliability/experiments/<id>.yml`) and replace every `<…>`. One authorisation may cover several experiments in one window; each experiment lists its own scope and abort conditions.

## Authorisation
```yaml
authorisation:
  id: RX-AUTH-<YYYYMMDD>-<n>
  approver: <role of the environment owner>        # written approval, never verbal
  orchestrator_go: <YYYY-MM-DD>
  environment: <name>                              # production only with the owner's written authorisation and a prior non-production pass
  window_utc: {start: <YYYY-MM-DDTHH:MMZ>, end: <YYYY-MM-DDTHH:MMZ>}
  experiments: [<RX ID>]
  error_budget_floor: <minimum remaining budget share to start, from the owner>
  blackout: [active incident, change freeze, peak period, <other>]
  announcements: [on-call, support, owners of neighbouring services, <…>]
  observers: [<role>]                              # at least one with authority to abort
  incident_path: incident-response with a named human incident commander
```

## Experiment
```yaml
- id: RX-<service>-<nn>
  failure_mode: <from the ranked list>
  source: <architecture element, dependency edge, postmortem ID, or budget consumer>
  hypothesis: If <fault> occurs in <scope>, <service> will <mitigation> so that <SLI> stays within <bound>; alert <name> fires within <N> min; recovery within <M> min.
  steady_state:
    slis: [<SLI ID: baseline value over reference window>]
    reference_window_utc: <start/end>
  fault:
    type: <dependency error | latency | packet loss | resource stressor | termination | zone impairment | failover | restore>
    tool: <name and pinned version>
    targets: [<resource IDs or selectors>]
    magnitude: <e.g. 300 ms added latency; 1 of 6 pods; 10% of synthetic traffic>
    duration: <minutes>
  blast_radius: <users, traffic share, resources affected at most>
  abort_conditions:                                # encoded in the tool where possible, plus a manual stop
    - <SLI below bound for N consecutive minutes>
    - <synthetic user probe failing>
    - <any impact outside the targets>
    - <unexpected alert or activity not explained by the plan>
    - <observer's request, or the window ends>
  expected_alerts: [<alert name: expected within N min>]
  runbooks: [<links>]
  rollback: <action that ends the fault and returns targets to their prior state; tool post-action if any>
  verification: <SLIs back to baseline; resources healthy; no residual fault>
```

## Result
```yaml
  result:
    run_utc: {start: <…>, end: <…>}
    verdict: held | not held | aborted | not run
    abort_event: <condition and time, if any>
    sli_during: <values>
    alerts_fired: [<name: time>]
    detection_time_min: <first fault to first notification>
    recovery_time_min: <first fault to SLIs back at baseline>
    rollback_verified: <time and evidence>
    evidence: [<dashboard export, metric extract, log extract with SHA-256>]
    findings: [{id: <F-nn>, description: <…>, owner: <role>, due: <YYYY-MM-DD>}]
    regression: <schedule or pipeline stage where this experiment now runs, or why not>
```
