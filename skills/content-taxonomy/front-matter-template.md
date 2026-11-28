# Front matter template

Metadata block for documents kept as files (docs-as-code). Field names follow the metadata matrix; replace values with terms from the estate's vocabularies. Platforms without front matter use page properties or labels with the same names.

```yaml
---
title: Rotate database credentials          # naming rules: task types start with a verb
summary: Rotate the primary database password without downtime.
type: how-to                                # from the content-type list
subject: [credentials, databases]           # 1-3 preferred terms
system: billing-service                     # product or system taxonomy
audience: [on-call engineer]                # roles, never names
owner: platform-team                        # team or role
content_class: operational                  # sets review cadence and end of life
last_reviewed: 2026-11-28                   # ISO 8601; set only by an owner's review
status: current                             # draft | current | deprecated | archived
replaces: null                              # path or ID of the superseded document
replaced_by: null
classification: internal                    # from the organisation's policy
---
```

Validation rules to enforce in review or CI:

| Field | Rule |
|---|---|
| `type`, `status`, `content_class`, `classification` | Value is in the allowed list |
| `subject`, `system` | Every value is a preferred term; entry terms are replaced by their preferred term |
| `owner` | Value is a current team or role |
| `last_reviewed` | ISO 8601 date, not in the future |
| `replaced_by` | Required when `status` is `deprecated` or `archived` and a replacement exists |
