---
name: performance-troubleshooting
description: Find why a host, VM, or container is slow with the USE method — utilisation, saturation, and errors per resource, then drill down against a baseline. Use when a system is slow, swapping, I/O-bound, throttled, or dropping packets, before tuning.
---

# Performance troubleshooting

## Rules
- Use the USE method as defined by its author: "For every resource, check utilization, saturation, and errors." Utilisation is the average time the resource was busy servicing work; saturation is the degree to which it has extra work it cannot service, often queued; errors is the count of error events (Brendan Gregg, "The USE Method", brendangregg.com/usemethod.html, last updated 2017-08-24, accessed 2026-11-28). Re-read the page when the method is disputed.
- Walk the resource list, not the tools you know; both the "streetlight" (familiar tools) and "random change" (tune and see) approaches are listed as anti-methods (brendangregg.com/methodology.html, accessed 2026-11-28). Never tune a live system to see whether it helps.
- Check errors first; they are quick to read and interpret.
- Sample at 1-second intervals over a stated window. Averages hide bursts: 70% averaged over a long interval can hide short bursts of 100% (usemethod.html).
- High utilisation is a bottleneck only with saturation confirmed. On devices that serve requests in parallel (SSD, NVMe, RAID), `%util` near 100% does not mean saturated (iostat(1), sysstat); judge by queue size (`aqu-sz`, formerly `avgqu-sz`) and latency against a baseline.
- Compare with a baseline: the same host at a good time, or a healthy peer. Without one, say so.
- Observability has overhead. `strace`, `perf record`, bpftrace, and DTrace on a production host need the orchestrator's approval with a time limit; prefer counters first.
- Code-level hot paths go to `performance-profiling`; capacity questions to `system-sizing`; any tuning to `system-change-procedure` with the same measurement before and after.

## First minute (Linux)
`uptime` · `dmesg | tail` · `vmstat 1` · `mpstat -P ALL 1` · `pidstat 1` · `iostat -xz 1` · `free -m` · `sar -n DEV 1` · `sar -n TCP,ETCP 1` · `top` — from "Linux Performance Analysis in 60,000 Milliseconds" (Brendan Gregg and the Netflix performance team, Netflix Technology Blog, 2015-11-30). Several need `sysstat`; when it is missing, use `/proc` and `ip -s link` rather than installing tools.

## USE checklist
| Resource | Utilisation | Saturation | Errors |
|---|---|---|---|
| CPU | `mpstat -P ALL 1` (100 − `%idle`); `vmstat 1` us + sy + st; macOS `top -o cpu`, `iostat 1` | `vmstat 1` `r` above CPU count; `/proc/pressure/cpu` `some`; macOS `uptime` load against CPU count | Machine-check lines in the kernel log; `perf` error events where the CPU provides them |
| Memory capacity | `free -m`; macOS `vm_stat 1`, `memory_pressure` | `vmstat 1` `si`/`so` above 0; `sar -B` `pgscank` + `pgscand`; `/proc/pressure/memory`; OOM kills (`journalctl -k -g 'Out of memory'`); macOS pageouts in `vm_stat`, `sysctl vm.memory_pressure` | EDAC counts (`host-diagnostics`); allocation failures in application logs |
| Storage device | `iostat -xz 1` `%util` (serial devices only); `pidstat -d 1` per process | `iostat -xz 1` `aqu-sz` above 1, `r_await`/`w_await` against baseline; `/proc/pressure/io` | I/O errors in the kernel log; SMART (`host-diagnostics`) |
| Storage capacity | `df -hT`, `df -i` (inodes) | Not defined; a full file system fails with `ENOSPC` | `ENOSPC` in logs |
| Network interface | `sar -n DEV 1` `rxkB/s`, `txkB/s` against link speed (`ethtool <IF>`); macOS `netstat -I <IF> 1` | `ip -s link` dropped, overruns; `sar -n EDEV 1`; `sar -n TCP,ETCP 1` `retrans/s` | `ip -s link` errors; `sar -n EDEV 1` `rxerr/s`, `txerr/s`; macOS `netstat -i` `Ierrs`, `Oerrs` |
| File descriptors, processes | `/proc/sys/fs/file-nr`; open files per process against `ulimit -n`; process count against `pid_max` | Waits for allocation | `EMFILE`, `ENFILE`, `EAGAIN` in logs |
| Thread and connection pools, locks | Busy share of the pool; lock held time (application metrics) | Queued requests or waiting threads | Rejections, timeouts |
| Container or cgroup | `cpu.stat` `usage_usec`; `memory.current` against `memory.max` | `cpu.stat` `nr_throttled`, `throttled_usec`; `cpu.pressure`, `memory.pressure`, `io.pressure` | `memory.events` `oom_kill` |
| Virtual machine | `%steal` (`mpstat`), `st` (`vmstat`): time the hypervisor gave to others | Rising steal with flat guest load | Cloud CPU credit exhaustion on burstable types (provider metrics) |

PSI lines read `some avg10= avg60= avg300= total=`: `some` is the share of time at least some tasks stalled, `full` all non-idle tasks; system-wide CPU `full` is undefined and reported as zero since kernel 5.13 (docs.kernel.org, "PSI - Pressure Stall Information", accessed 2026-11-28). Sources for the checklist: brendangregg.com/USEmethod/use-linux.html and use-macosx.html (accessed 2026-11-28). Windows notes: `Get-Counter '\Processor(_Total)\% Processor Time','\System\Processor Queue Length','\Memory\Available MBytes','\Memory\Pages/sec','\PhysicalDisk(*)\Avg. Disk Queue Length','\Network Interface(*)\Bytes Total/sec' -SampleInterval 1 -MaxSamples 60`.

## Procedure
1. **Frame.** Symptom and metric (latency, throughput, response time), since when with time zone, host or fleet scope, what changed, the target from the brief or SLO, and the baseline available.
2. **Resource list.** Enumerate the host's resources from the checklist, adding the controllers, pools, and limits this workload uses.
3. **Errors first,** then utilisation and saturation per resource, sampled at 1 s over the same window; save raw output in `.cache/<YYYYMMDD>_<topic>/`.
4. **Flag** resources with saturation or errors, and utilisation above about 70% sustained on serial devices (guidance from usemethod.html, not a threshold).
5. **Characterise the workload** on the flagged resource: who causes the load (process, user, client address), why (code path, stack), what it is (IOPS, throughput, request type), and how it changes over time (methodology.html). Use `pidstat`, `top`, `ss -tanp`, `iotop` where installed.
6. **Drill down** from the resource to the process, thread, file, device, or setting; stop at the level where a change can be named. Hand code paths to `performance-profiling` and SQL to the database engineer.
7. **Confirm** with a discriminating observation (the queue drains when that process pauses, latency follows the cron schedule), not by changing settings.
8. **Propose** options with one **Recommendation**: remove or reschedule the load, the plain off-switch for the feature causing it, a native setting, then capacity. Prepare the chosen one with `system-change-procedure`, including the before-and-after measurement.

## Output
| Resource | Utilisation | Saturation | Errors | Window (local, UTC), interval | Baseline | Verdict |
|---|---|---|---|---|---|---|

Then: the bottleneck with evidence and confidence, the workload characterisation, resources checked and found healthy, resources not checked and why, and options with one Recommendation.

## Quality checklist
- [ ] Every resource on the list has utilisation, saturation, and errors, or a stated reason it was not checked.
- [ ] Windows, sampling intervals, and the baseline are stated.
- [ ] `%util` was not read as saturation on parallel devices.
- [ ] The bottleneck is confirmed by observation, not by a trial change.
- [ ] The USE definitions and checklist sources are cited with access dates.
- [ ] Each proposed change has a before-and-after measurement defined.

## Pitfalls
- Stopping at the first busy resource when another is saturated or erroring.
- Reading a one-minute average or load average as proof of saturation.
- Treating steal time, cgroup throttling, or a burstable instance's exhausted credits as a guest problem.
