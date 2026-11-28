---
name: web-performance
description: Measure and improve web front-end performance — Core Web Vitals from field data, CI budgets, bundle splitting, images and fonts, caching, and rendering strategy. Use when a page is slow, misses a Core Web Vitals target, or when choosing rendering.
---

# Web performance

## Rules
- Field data decides; lab data diagnoses. A lab improvement is a hypothesis until the field p75 moves.
- A local browser run (Lighthouse, automated scans) is a heavy job: size and run it within the machine budget in `e2e-testing` (low priority, capped parallelism, peak CPU and RAM reported).
- Take targets and budgets from the brief, `nfr-specification`, or the agreed baseline. Never invent them; the thresholds below are Google's published guidance, not a contract.
- Measure before changing and fix the largest measured contributor first, one change at a time, with repeated runs and variance (`performance-profiling` discipline).
- Track metrics, not the Lighthouse score: the score is a weighted composite whose weights change between Lighthouse versions.
- A change of rendering strategy, framework, or CDN is an architecture decision for the tech lead (`decision-record`), not a fix.

## Core Web Vitals
Assessed at the 75th percentile of page loads, segmented by mobile and desktop. Verified 2026-11-28 at https://web.dev/articles/vitals, /lcp, /inp, /cls, /ttfb, /fcp.

| Metric | Measures | Good | Poor | Core Web Vital |
|---|---|---|---|---|
| Largest Contentful Paint (LCP) | Loading | ≤ 2.5 s | > 4.0 s | Yes |
| Interaction to Next Paint (INP) | Responsiveness to clicks, taps, and key presses (not hover or scroll) | ≤ 200 ms | > 500 ms | Yes — replaced First Input Delay (FID) on 2024-03-12 |
| Cumulative Layout Shift (CLS) | Visual stability (largest burst of shifts) | ≤ 0.1 | > 0.25 | Yes |
| Time to First Byte (TTFB) | Server and network | ≤ 0.8 s (rough guide) | > 1.8 s | No — diagnostic |
| First Contentful Paint (FCP) | First render | ≤ 1.8 s | > 3.0 s | No — diagnostic |

Values between good and poor need improvement. Stop citing FID; it is no longer a Core Web Vital.

## Field and lab
| | Field (real users) | Lab (synthetic) |
|---|---|---|
| Sources | Real-user monitoring with the `web-vitals` library or the project's RUM; Chrome UX Report (CrUX) | Lighthouse, browser DevTools performance panel, WebPageTest |
| Strengths | Real devices, networks, caches, and behaviour; the only true INP | Reproducible; full traces for diagnosis; runs before release |
| Limits | CrUX is a 28-day rolling window, covers only opted-in Chrome users on desktop and Android, and only public, sufficiently popular pages | One device and network; cannot predict real interactions, so INP is approximated by Total Blocking Time (TBT) |
| Use for | Targets, prioritisation, confirming a fix | Diagnosing, comparing changes, CI budgets |

State the lab settings (device, CPU throttling, network profile, cache state) and match them to the p75 field device class.

## Diagnosis
| Metric | Break it down into | Typical fixes |
|---|---|---|
| LCP | TTFB (guidance ~40%), resource load delay (< 10%), resource load duration (~40%), element render delay (< 10%) — web.dev guidance, not strict rules | Server or CDN response time; LCP image discoverable in the HTML with `fetchpriority="high"` (one or two images at most) and never `loading="lazy"`; preload resources referenced only from CSS or JavaScript; smaller images; fewer render-blocking scripts and styles |
| INP | Input delay, processing duration, presentation delay | Break up long tasks (> 50 ms) and yield to the main thread (`scheduler.yield()` is not Baseline as of 2026-11-28 — feature-detect with a `setTimeout` fallback); update the UI first and defer the rest; avoid forced synchronous layout; keep the DOM small; `content-visibility` for off-screen content |
| CLS | Shift sources in the trace | `width` and `height` or `aspect-ratio` on images, video, and embeds; reserved space for ads, banners, and injected content; fallback fonts with metric overrides; animate `transform` only; keep pages eligible for the back/forward cache |

## Levers
| Area | Practice |
|---|---|
| Budgets | Per route: compressed JavaScript and CSS bytes, image bytes, request count, third-party count, plus LCP, CLS, and TBT in the lab. Enforce in CI (bundler size limits, Lighthouse CI assertions); a breach fails the build or needs an approved exception |
| Bundle analysis | Run the bundler's analyser on the production build; list the largest modules, duplicates, and unused code; check that tree-shaking works |
| Code splitting | Split by route, then by interaction (dynamic import for dialogs, editors, charts); keep the first route's critical path small; avoid splitting so fine that requests cascade |
| Dependencies | Weigh size before adding; replace heavy libraries through `dependency-evaluation` |
| Images | AVIF or WebP with a fallback where the support policy requires; responsive `srcset` and `sizes`; dimensions always set; lazy-load below the fold only; resize on a CDN or at build time |
| Fonts | WOFF2, subset to the needed character ranges, few families and weights, preload the critical one; `font-display: optional` avoids re-layout, `swap` shows text sooner at the cost of a shift unless metric overrides match the fallback |
| Caching | Hashed static assets: `Cache-Control: max-age=31536000` (plus `immutable`); HTML: `no-cache` with `ETag` revalidation; user-specific responses `private`; sensitive responses `no-store` (https://web.dev/articles/http-cache) |
| Third parties | Inventory each script with owner and purpose; load `async` or `defer`; use facades for embeds; remove the unused |

## Rendering strategies
| Strategy | Gains | Costs |
|---|---|---|
| Client-side rendering | Simple hosting; rich app-like navigation | Content waits on JavaScript; LCP and INP worsen as JavaScript grows |
| Server-side rendering | Fast FCP; content in the HTML | Higher TTFB per request unless cached; server cost |
| Static rendering | Consistently fast TTFB and FCP from a CDN | Only for content known at build time; rebuilds or revalidation for changes |
| Streaming server rendering | First bytes and FCP sooner | Gains depend on how much client JavaScript remains |
| Hydration (full) | Server HTML plus client interactivity | Looks ready before it responds; duplicated data and work hurt INP |
| Progressive or partial hydration, islands | Less JavaScript on the main thread | Harder to implement; framework-dependent; complicates caching |

Source: https://web.dev/articles/rendering-on-the-web (updated 2026-01-05). Prefer mostly HTML with minimal JavaScript unless the product needs otherwise.

## Procedure
1. **Target.** Route or page, metric, device class, current field p75, target, and budget.
2. **Field baseline** from RUM or CrUX, segmented by route and device; note sample size.
3. **Lab reproduction** with stated settings; repeat runs (guidance: at least five) and record variance.
4. **Diagnose** with the breakdown table and a performance trace; attribute the cost to code, assets, or third parties.
5. **Fix** the largest contributor; one change per measurement.
6. **Verify** in the lab under identical settings — the gain exceeds variance — and run the related tests.
7. **Guard** with a budget in CI and a RUM dashboard or alert on the field p75.
8. **Confirm in the field** after release (RUM within days; CrUX after its 28-day window).

## Output
| Route | Device | Metric | Field p75 before | Lab before | Lab after | Runs | Target | Status |
|---|---|---|---|---|---|---|---|---|

Then: budget table (route | budget | current | limit enforced where), trace evidence for each fix, lab settings, and the field confirmation plan.

## Quality checklist
- [ ] Targets come from the brief, NFRs, or baseline, and thresholds are cited with their date.
- [ ] Field and lab data are both reported and not confused; INP is reported from the field only.
- [ ] Every fix is backed by a trace or analysis showing it addressed a top contributor.
- [ ] Lab gains exceed run-to-run variance under identical settings.
- [ ] A budget or alert guards each result.

## Pitfalls
- Optimising a fast developer machine on a fast network while the p75 user has a mid-range phone.
- Lazy-loading or deprioritising the LCP image, or marking many images high priority.
- Declaring victory from one Lighthouse run, or from a score rise that came from a Lighthouse version change.
