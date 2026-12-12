---
name: e2e-testing
description: Write and run Playwright or other browser end-to-end tests for critical journeys — user-facing selectors, isolated data, condition waits, flake control, machine-sized workers. Use when adding browser tests or fixing a slow, flaky, or heavy suite.
---

# End-to-end testing

## Rules
- Cover critical user journeys only. Everything provable at unit, component, integration, or contract level belongs there (`automated-testing`); the end-to-end suite stays small and fast enough to run on every merge.
- Test what users see and do, through the same interface they use. Never assert on implementation details (component state, CSS classes, internal calls).
- Every test is isolated: its own data, its own session, no dependence on order or on another test's leftovers.
- Wait for conditions, never for time. A fixed sleep is a defect.
- A retry that passes is a flaky test, not a pass. Retries exist only together with flake tracking.
- Test only what you control. Stub third-party services at the network boundary; never send real emails, payments, or messages.
- Synthetic accounts and data only. Never run against production except an approved read-only smoke test.
- Each journey asserts its success path and its failure paths, including edge inputs, a rejected action that must stay rejected, and an unusual but valid action that must succeed.
- Run the end-to-end tests at the end of the story or epic (the end-of-unit run), only for journeys the changes touch (`operating-principles` §5).
- A local run must never make the user's machine lag: measure the machine first, size the workers to the measured headroom and the heavy-job cap in CLAUDE.md, run at low priority, watch usage during the run, and report the peak (Machine budget, below).
- Test artefacts stay out of version control: Playwright `test-results/`, `playwright-report/`, `blob-report/`, `playwright/.cache/`, `playwright/.auth/` (holds session state), and the Playwright MCP `.playwright-mcp/` folder must be git-ignored. Check `.gitignore` before the first run; if they are not ignored, add them or tell the orchestrator.

## Journey selection
| Include when the journey… | Examples |
|---|---|
| Earns or protects revenue | Checkout, subscription change |
| Gates access | Sign-up, sign-in, password reset |
| Is the product's core task | Create and publish the main object |
| Carries compliance or data-loss risk | Consent, export, deletion |
| Broke in production before | The regression path of a past incident |

Each journey is one test (or a few) from entry to success condition, plus its most likely failure path. Record the list with its owner; the QA engineer owns the selection in the test strategy, and whoever changes a journey updates its test.

Rank candidate journeys with the product risk table in `test-strategy`.

## Selectors
| Priority | Locate by | Example |
|---|---|---|
| 1 | Role and accessible name | `getByRole('button', { name: 'Place order' })` |
| 2 | Label | `getByLabel('Email')` |
| 3 | Visible text, placeholder, alt text | `getByText('Order confirmed')` |
| 4 | Dedicated test ID | `getByTestId('order-total')` — when no user-facing handle exists or the text is dynamic |
| Never | CSS structure, generated class names, XPath, nth-child | Breaks on every restyle |

A selector that cannot find an element by role or label often reveals an accessibility defect; report it instead of reaching for a test ID. (Testing Library query priority and Playwright best practices, both checked 2026-11-28.)

## Data and isolation
| Concern | Control |
|---|---|
| Test data | Create it per test through an API or seed script, with unique identifiers per test and worker; never depend on shared pre-existing records |
| Authentication | Sign in once per role in a setup step and reuse the stored session; one dedicated test covers the sign-in UI itself |
| Third parties | Intercept and stub at the network layer with recorded, reviewed responses |
| Time, locale, time zone | Pin them in the browser context; control the clock where the runner supports it |
| Parallelism | Design every test to run in parallel; a test that cannot is a design smell to fix, not to serialise. How many run at once is set by the machine budget, not by the number of tests |
| Environment | Ephemeral or dedicated test environment with a known build; record the build ID with the results |

## Waiting
| Wait for | Use | Never |
|---|---|---|
| Element ready | Auto-waiting locator actions | Fixed sleeps |
| Expected UI outcome | Auto-retrying ("web-first") assertions such as "is visible" or "has text" | Reading a value once and asserting on it |
| A specific request or response | The runner's wait-for-response with a predicate | "Network idle" (discouraged by Playwright: rely on assertions instead) |
| Navigation | An assertion on the new URL or heading | Waiting for the load event alone |

## Flake control
- Retries: 0 locally; at most 1–2 in CI (guidance). The runner must report retried passes as flaky (Playwright labels them "flaky").
- Every flaky test gets an owner and a ticket on first sight. Quarantine (skip with a reason and an expiry date) only when it blocks others; prefer running it as non-blocking where the pipeline supports that, skip otherwise; a quarantined test is fixed or deleted before its expiry.
- Fix the root cause (`root-cause-debugging`): typical causes are shared data, missing waits, animation, test order, and real timeouts in the application.
- Track the flaky rate per test over time; a rising rate is a quality signal about the application too.
- Measure, classify, quarantine, and verify fixes with `flaky-test-triage`.

## Failure artifacts
| Artifact | When | Note |
|---|---|---|
| Trace (DOM snapshots, network, console, actions) | On the first retry, or on failure | The fastest diagnosis; keeping it on for every test is expensive |
| Screenshot | On failure | Full page plus the failing element |
| Video | Kept on failure only | Optional; traces usually suffice |
| Console and network log | On failure | Includes application errors the assertion did not catch |

Artifacts can contain cookies, tokens, and personal data: use synthetic accounts, restrict access, and set a short retention.

## Browser matrix
| Option | Catches | Cost |
|---|---|---|
| A. One engine (Chromium) on every run | Functional regressions | Fastest and least flaky; misses engine-specific bugs (WebKit and Firefox layout, form controls, media) |
| B. Chromium per merge, full matrix (Chromium, Firefox, WebKit) nightly and before release | Most engine bugs, a day late at worst | Matrix runtime and flake triage once per night |
| C. Full matrix on every run | Engine bugs before merge | About three times the runtime and flake surface on every merge |

**Recommendation:** B, with engines weighted by the product's real traffic share. Add mobile viewports for responsive journeys; emulation is viewport, touch, and user agent, not a real device. Playwright's WebKit and Firefox are patched builds, not branded Safari or Firefox, and media codecs differ by platform; run branded Chrome or Edge channels, WebKit on macOS, or real devices when codecs, enterprise policies, or iOS behaviour matter (https://playwright.dev/docs/browsers, checked 2026-11-28). GPU rendering (Machine budget, step 3) applies to the Chromium runs only; Firefox and WebKit stay as Playwright launches them, so a GPU-dependent journey that must also pass there is checked on software in those engines.

## Machine budget
Browsers, the application under test, and its local services share the machine with the user. Every local run goes through the five steps below; save their output in `.cache/<YYYYMMDD>_<topic>/`. CI runners are sized by the pipeline, but the run still reports its peak.

**1. Measure just before the run.**

| Measure | Linux | macOS |
|---|---|---|
| Logical cores (C) | `nproc` | `sysctl -n hw.logicalcpu` |
| 1-minute load (L) | `cut -d' ' -f1 /proc/loadavg` | `sysctl -n vm.loadavg` |
| Available RAM (A) and total | `free -m` (`available` and `total` columns) | `memory_pressure`, `vm_stat` (`performance-troubleshooting`) |
| Stall pressure | `some avg10` in `/proc/pressure/cpu` and `/proc/pressure/memory`: share of time some tasks waited (docs.kernel.org, "PSI", accessed 2026-11-28) | Not available |
| Heavy jobs already running (H) | Builds, test runners, containers, browsers: `ps`, `docker ps`, and jobs other agents reported | Same |

Do not start when L exceeds C, A is below 20% of total RAM, or H has reached the heavy-job cap: wait and measure again, or report to the orchestrator. (`hw.logicalcpu` replaces the deprecated `hw.ncpu`: sysctl(3), manp.gs/mac/3/sysctl, accessed 2026-11-28.)

**2. Size the workers.** Per-worker memory R is measured, not assumed: run one worker on one representative journey with the sampler below; R = available RAM before − lowest available RAM during that run. Record R with the suite and measure again when browsers or the application change. Then, as guidance derived from the CLAUDE.md reserve (half the CPU and 4 GB of RAM stay free):

`workers = max(1, min(heavy-job cap − H, floor(C / 2 − L), floor((A − 4 GB) / R)))`

Example with illustrative values: C = 16, L = 2.3, A = 44 GB, R = 1.5 GB, cap 4, H = 1 gives min(3, 5, 26) = **3 workers**. Record which term bound the result. If CLAUDE.md states no machine limits, use the CPU and memory terms alone and tell the orchestrator.

Pass the number explicitly on the command line. The Playwright default is 50% of logical cores ("Number of concurrent workers or percentage of logical CPU cores", playwright.dev/docs/test-cli, accessed 2026-11-28), and its documented config example `workers: process.env.CI ? 2 : undefined` falls back to that default locally (playwright.dev/docs/test-parallel, accessed 2026-11-28); neither looks at the current load or other jobs. Other runners' flags: `automated-testing`.

```sh
nice -n 10 npx playwright test --workers=<N>
```

On Linux, add `ionice -c3` for disk-heavy runs (the idle I/O class gets disk time only when no other program asks for it, ionice(1)). An optional hard ceiling: `systemd-run --user --scope -p CPUQuota=<N×100>% -p MemoryHigh=<bytes> -- nice -n 10 npx playwright test --workers=<N>`; `CPUQuota` is relative to one CPU and `MemoryHigh` throttles above the limit (systemd.resource-control(5)). A throttled browser times out, so the ceiling is a safety net, not a substitute for fewer workers. Local services in containers get limits too (`container-build`).

**3. Choose the renderer.** Playwright's default headless Chromium draws with SwiftShader on the CPU. A GPU speeds up canvas, WebGL, maps, and video, and does nothing for plain DOM and CSS pages. Measured 2026-12-12 on one Linux machine with an NVIDIA RTX 4060 Ti, headless shell with `--use-angle=vulkan`: a WebGL loop 17 → 2 ms, 3,000 Canvas2D gradient fills 2,959 → 116 ms, a 2,000-box CSS animation page no CPU saving. The GPU never changes step 2: the worker count still comes from the measured CPU, RAM, and heavy-job cap, and the GPU and its driver are shared with the user's desktop.

The runtime decides by measurement, not by a hardware list (`ccrew gpu`): it starts the project's own Chromium once per candidate launch configuration under a timeout, reads `UNMASKED_RENDERER_WEBGL`, and accepts only a non-software renderer (SwiftShader, llvmpipe, softpipe, Microsoft Basic Render, and anything containing "Software" are rejected). Candidates: Linux ANGLE on Vulkan, then GL-EGL; macOS Metal and Windows D3D11 by default; WSL2 adds Mesa d3d12. With two GPUs the discrete one is preferred when it passes, else the integrated one, else software. The result is cached in `.cache/<YYYYMMDD>_gpu-probe/` and probed again when the OS, CPU architecture, GPU, driver, container state, or browser build changes.

```sh
ccrew gpu probe        # once per machine (and after a change above); prints the renderer, the launch options, every candidate tried.
                       # It starts the Playwright found in this folder's node_modules, so run it only in a project you trust
```

| `CLAUDE_CREW_GPU` | Behaviour |
|---|---|
| `auto` (default, also unset) | Use the GPU when the probe passes, else software, silently; the reason is in `ccrew gpu probe`. `CI` set: software, nothing probed |
| `on` | Use the GPU, or fail loudly with the reason (exit 4); the probe runs even where nothing was detected and in CI |
| `off` | Software rendering; nothing is probed |

A GPU that has no DRM node (an Arm Mali with the kbase driver on `/dev/mali0`, an older Jetson `nvgpu`) is not detected, so `auto` skips it: use `CLAUDE_CREW_GPU=on` there. A set `CI` variable (not empty, `0` or `false`) keeps `auto` on software, so a GPU runner uses the GPU only with `CLAUDE_CREW_GPU=on`; a headless server, a missing or broken GPU, and a container without passthrough stay on software without failing; a container gets the GPU only with `--device /dev/dri` (Mesa) or `--gpus all` plus `NVIDIA_DRIVER_CAPABILITIES` including `graphics` (`compute,utility` alone is not enough). A project without the claude-crew runtime (plugin only, no `ccrew`) runs on software: say so in the report. Firefox and WebKit are not changed; whether they use the GPU headless is unverified, so they count as software.

A `playwright.config.ts` reads the decision and spreads it into `use`. Playwright imports the config again in every worker (and after a worker restart; Playwright 1.65.2, `lib/worker/workerProcessEntry.js`), and workers inherit the main process's environment (`lib/runner/index.js`, `env: {...process.env}`), so the snippet stores the answer in `CLAUDE_CREW_GPU_OPTIONS` and `ccrew gpu options` runs once per run. `launchOptions.env` is given whole, because the Playwright docs do not say whether it extends `process.env`; the project's own `launchOptions` are merged, not replaced:

```ts
import { execFileSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

type GpuOptions = { channel?: string; args: string[]; env: Record<string, string> };

function gpuOptions(): GpuOptions {
  const memo = process.env.CLAUDE_CREW_GPU_OPTIONS;           // set by the first load; workers inherit it
  if (memo) return JSON.parse(memo);
  // Windows has no `ccrew` shim (`ccrew install-shim` writes a sh script) and execFileSync cannot start a .cmd file
  // without a shell (nodejs.org, child_process, 2026-12-12), so Windows runs the runtime's gpu.py directly.
  const runtime = join(process.env.CLAUDE_CONFIG_DIR ?? join(homedir(), '.claude'), 'claude-crew', 'gpu.py');
  const [cmd, args] = process.platform === 'win32' ? ['python', [runtime, 'options']] : ['ccrew', ['gpu', 'options']];
  let text = '{"args":[],"env":{}}';                            // software
  if (process.platform !== 'win32' || existsSync(runtime)) {    // python exits 2 for a missing script, so check first
    try {
      text = execFileSync(cmd, args, { encoding: 'utf8', timeout: 240_000 });
    } catch (e: any) {
      if (e.status === 4 || e.status === 5) throw e;          // CLAUDE_CREW_GPU=on without a GPU, or a bad value: fail loudly
      // no runtime (ENOENT), an older ccrew without `gpu` (exit 2), a timeout, a crash: software
      console.warn(`GPU probe skipped (${e.code ?? e.status ?? e.signal}): software rendering`);
    }
  }
  process.env.CLAUDE_CREW_GPU_OPTIONS = text;
  return JSON.parse(text);
}

const gpu = gpuOptions();
const base: { args?: string[]; env?: Record<string, string> } = {};  // the project's own launchOptions, if any
export default defineConfig({
  use: {
    ...(gpu.channel ? { channel: gpu.channel } : {}),
    launchOptions: { ...base, args: [...(base.args ?? []), ...gpu.args], env: { ...process.env, ...(base.env ?? {}), ...gpu.env } },
  },
});
```

Only exit 4 (`on` without a GPU) and exit 5 (a bad `CLAUDE_CREW_GPU` value) stop the run; exit 2 is what an older `ccrew` without the `gpu` command gives, so it means software; any other failure, a timeout included, means software. In the default mode the tool exits 0 even without a GPU. The Windows branch has not been run on Windows (unverified).

If the suite sets its own `channel`, pass it (`ccrew gpu options --channel chrome`) so the probe uses the same browser.

**4. Watch during the run.** Start a sampler before the run and stop it after; check the log while the run is in progress.

```sh
LOG=.cache/<YYYYMMDD>_<topic>/resources.log
( while :; do   # about every 5 s: UTC time, 1-minute load, CPU idle %, available MB, GPU % ("-" when not measured)
    printf '%s %s %s %s %s\n' "$(date -u +%H:%M:%S)" "$(cut -d' ' -f1 /proc/loadavg)" \
      "$(vmstat 1 2 | awk 'END{print $15}')" "$(free -m | awk '/^Mem:/{print $7}')" \
      "$(ccrew gpu util 2>/dev/null | awk '$1=="gpu"{gsub("%","",$2); print $2; f=1} END{if(!f) print "-"}')"
    sleep 4
  done ) > "$LOG" & SAMPLER=$!
nice -n 10 npx playwright test --workers=<N>; STATUS=$?   # keep the runner's exit status
kill "$SAMPLER"
```

Column 15 of `vmstat` is `id` in procps-ng 4.0.4; check the header on other versions. `ccrew gpu util` reads `nvidia-smi`, the amdgpu sysfs `gpu_busy_percent`, `intel_gpu_top`, `radeontop`, or (macOS, only as root) `powermetrics`, and prints `not measured` when none works; the highest reading wins. On macOS, sample with `top -l 0 -s 5 -n 0` (logging mode, 5 s delay, no process rows) and keep its CPU and memory summary lines. When the 1-minute load stays above C or available RAM stays below 20% for two consecutive samples (guidance), stop the run, rerun with half the workers, and report the breach.

**5. Report the peak.** `awk 'NR==1||$3<i{i=$3} NR==1||$4<a{a=$4} $2>l{l=$2} $5!="-"{if(!m||$5+0>g)g=$5+0; m=1} END{print "peak CPU %", 100-i, "lowest available MB", a, "peak load", l, "peak GPU %", (m?g:"not measured")}' "$LOG"`. Peak RAM used = total − lowest available, in GB and as a share of total. Report the renderer actually used (the `renderer` field of `ccrew gpu probe --json`, or "software" with its reason).

## Procedure
1. List the journeys with the selection table; confirm the list and owner.
2. For each journey, write the steps and success condition from the user's view, plus one failure path.
3. Build data setup and teardown through APIs; set up stored sessions per role.
4. Write the test with user-facing selectors and condition waits. Do not run it during the build. In the end-of-unit run, add a flake check for new and changed journeys: repeat them (guidance: at least ten times, `--repeat-each=10`) with the worker count from the machine budget, counting the repeats in that budget. This is part of the one end-of-unit run, not a separate loop; a test that fails any repeat goes to `flaky-test-triage`.
5. Configure retries, flake reporting, artifacts, and the browser matrix. Keep any fixed worker number in the shared config for CI only; local runs pass `--workers` from the machine budget. Read the GPU decision into the config once (Machine budget, step 3).
6. Report runtime, flaky tests, gaps, and the machine budget with its peaks and the renderer used.

## Output
| Journey | Owner | Test | Failure path covered | Browsers | Data setup | Runtime | Flaky runs (last N) |
|---|---|---|---|---|---|---|---|

**Machine budget:** cores C · load before · available RAM before · per-worker RAM R · workers (binding term) · renderer used (the WebGL renderer string, or "software" with the reason) · peak CPU % · peak RAM used (GB, % of total) · peak GPU % (or "not measured") · peak 1-minute load · breaches and reruns · duration

Then: the command that runs the suite, the matrix and its trade-off, and the flaky-test register (test | first seen | cause | owner | ticket | quarantine expiry).

## Quality checklist
- [ ] Every test maps to a listed critical journey; nothing duplicates a lower-level test.
- [ ] Selectors use role, label, or text; test IDs are justified; no CSS or XPath structure.
- [ ] Each test creates its own data and passes alone, in parallel, and in the end-of-unit flake check.
- [ ] The test artefact folders are git-ignored, or the orchestrator was told.
- [ ] No fixed sleeps or network-idle waits.
- [ ] Retried passes are reported as flaky and every flaky test has an owner and ticket.
- [ ] The browser matrix is stated with its trade-off.
- [ ] Local workers were sized from a measurement taken just before the run, passed explicitly, kept within the heavy-job cap, and run with `nice`.
- [ ] Peak CPU, peak RAM, and peak load are reported with the worker count; every breach is reported with its rerun.
- [ ] The renderer actually used and the peak GPU utilisation (or "not measured") are reported; the worker count was not raised because a GPU was present.
- [ ] A run that needs the GPU says so with `CLAUDE_CREW_GPU=on`; CI and servers without a GPU stay on software and never fail for it.

## Pitfalls
- Hundreds of end-to-end tests duplicating unit coverage, giving a slow suite that people learn to ignore.
- Raising retries until the build goes green, hiding real race conditions in the application.
- Tests that share one seeded user and pass only in a fixed order.
- Trusting the runner's default worker count on a machine already busy with a build, containers, or another agent's tests, so the user's editor and browser stall.
- Leaving the application server and its database containers out of the budget: they compete with the browsers for the same cores and memory.
- Treating the GPU as free capacity: it speeds up canvas, WebGL, maps, and video only, and shares the desktop's GPU and driver. Hard-coding `--use-angle` or `--enable-features` in a shared config instead of the probed options also breaks CI and replaces Playwright's own `--enable-features` list (Chromium keeps only the last value of a repeated switch).
