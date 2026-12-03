# Screen — <name>

Sections 1–11 apply to every screen; section 12 only to parity or clean-room work.

| Field | Value |
|---|---|
| Flow / step | <link to the flow, step number> |
| User task | |
| Entry points | |
| Success condition | |
| Version / date | vX.Y — YYYY-MM-DD |

## 1. Content priority
1. <first>
2. <second>
3. <on demand>

## 2. Wireframe
```text
+--------------------------------------------------+
| Header: title                      [Primary CTA] |
+--------------------------------------------------+
| Filters            | Main content                |
|                    |                             |
+--------------------------------------------------+
```

## 3. Components
| Region | Component (variant) | Notes |
|---|---|---|

## 4. Data fields
| Field | Label | Source | Format | Truncation | Empty value |
|---|---|---|---|---|---|

## 5. Actions
| Action | Type (primary / secondary / destructive) | Enabled when | Disabled reason shown | Result |
|---|---|---|---|---|

## 6. States
<link to the interaction-states matrix>

## 7. Responsive behaviour
| Breakpoint | Layout changes |
|---|---|

## 8. Keyboard and focus
| Order | Element | Notes (shortcuts, focus management) |
|---|---|---|

## 9. Accessibility notes
<landmarks, headings, labels, live regions>

## 10. Copy
| String ID | Text | Notes |
|---|---|---|

## 11. Analytics
| Event | Properties | Trigger |
|---|---|---|

## 12. Parity UI contract (parity or clean-room work only)
Ready to build: measured reference <link> · copy ruled <date, approver role> · missing: <none / list, returned to specification side>

### 12.1 Routes
| Route (our naming) | Entry points | Deep link |
|---|---|---|

### 12.2 Layout per breakpoint
| Breakpoint (CSS px) | Theme | Region | Order | Size and position (measured) |
|---|---|---|---|---|

### 12.3 Components
| Element | Component (variant, `design-system`) | New component justification |
|---|---|---|

### 12.4 Interactions and events
| Element | Trigger | Response | Focus after |
|---|---|---|---|

### 12.5 Animation
| Element | Motion | Duration (ms) | Easing | Reduced motion |
|---|---|---|---|---|

### 12.6 Use cases
| Use case | Parity rows | Steps |
|---|---|---|

### 12.7 Data and permissions
| Field or action | Source | Roles that see it | Roles that may act |
|---|---|---|---|

### 12.8 Edge cases
| Case | Expected behaviour |
|---|---|

### 12.9 Acceptance checks
```gherkin
Scenario: <use case or edge case>
  Given <state with our test data>
  When <action>
  Then <observable outcome>
```

### 12.10 Coverage
| Parity row | Specification ID | Covered here | Note |
|---|---|---|---|

### 12.11 Review
| Reviewer role | Date | Ruling |
|---|---|---|

### 12.12 Measured reference
<link to the UI measurement record: viewports, themes, pixel ratios, fixture, simulated rows>
