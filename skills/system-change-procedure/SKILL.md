---
name: system-change-procedure
description: Prepare a minimal, reversible host change for approval — diagnosis first, targeted backup, and dry-run, apply, verify, and rollback scripts for the orchestrator. Use before changing a host setting, boot parameter, service, package, driver, or disk.
---

# System change procedure

## Rules
- No change without a diagnosis that names the cause with evidence and confidence (`host-diagnostics`, `performance-troubleshooting`, `log-analysis`). A change made to see whether it helps is guess-and-check: research the problem first (`desk-research`) and design an observation that discriminates instead.
- Confirm with the requester, through the orchestrator, the intended outcome, the acceptance metric, the window, the acceptable side effects, and whether simply disabling the feature is acceptable, before writing the procedure.
- Offer the plain off-switch first: disable the feature, service, or power state that causes the fault. Elaborate workarounds come only when the off-switch is unacceptable and the reason is recorded.
- Prefer native, built-in mechanisms over custom glue (table below); never edit files a package manager owns or files that are generated.
- Change one thing per procedure, the smallest change that meets the acceptance metric.
- Back up only what the rollback needs, in one directory named for the change, removed at close. If the rollback is a stated step that needs no copy (delete the drop-in this change created, unhold a package, re-enable a service), take no copy. Never leave `*.bak`, `*.orig`, or dated copies beside originals.
- Rollback restores runtime state as well as files: a removed configuration file does not reset a value already loaded.
- Disk operations name the disk by serial number and WWN, use `/dev/disk/by-id/` paths, and re-check the serial immediately before each step, aborting on mismatch. Never use `/dev/sdX`, `diskN`, or `PhysicalDriveN` alone.
- No destructive steps. If the only remedy destroys data (repartition, reformat, wipe, reinitialise an array), stop and report options with a verified backup (`backup-restore`) and the owner's decision.
- Privileged commands are listed in one batch, each with its reason, expected effect, and rollback, and run only through the method the orchestrator approves; the agent never elevates itself.
- For remote changes to boot, network, firewall, or SSH settings, confirm console or out-of-band access first and schedule an automatic rollback that is cancelled after verification (`systemd-run --on-active=10min <ROLLBACK_COMMAND>`).

## Native mechanisms
| Need | Use | Avoid |
|---|---|---|
| Change a systemd unit | `systemctl edit <UNIT>` drop-in under `/etc/systemd/system/<UNIT>.d/` | Editing `/usr/lib/systemd/system/` (overwritten on update); `systemctl revert` when other drop-ins exist (it removes all of them) |
| Kernel runtime parameter | `/etc/sysctl.d/<NN>-<topic>.conf`; check precedence with `systemd-analyze cat-config sysctl.d` | `echo` into `/proc/sys` from `rc.local` |
| Kernel boot parameter | Distribution tool: `/etc/default/grub` plus `update-grub` or `grub2-mkconfig`, or `grubby --update-kernel` | Editing generated `grub.cfg` |
| Module option or blacklist | `/etc/modprobe.d/<topic>.conf`, initramfs rebuilt if the module loads early | Renaming module files |
| Disable a service or feature | `systemctl disable --now <UNIT>`, `systemctl mask` when something else starts it | Deleting unit files |
| Pin a package version | `apt-mark hold`, `dnf versionlock` (plugin) | Removing repositories |
| Scheduled job | systemd timer or the existing cron | Background `while sleep` loops |
| macOS | `pmset`, `defaults`, `launchctl` with a LaunchDaemon plist, `tmutil localsnapshot` before the change | Editing files under `/System` |
| Windows | Documented policy or registry setting, `Set-Service`, `powercfg`, `Checkpoint-Computer` before the change | Undocumented registry keys |

## Procedure
1. **Diagnose.** Summarise the evidence and confidence. At Low confidence, stop: research and observe, do not change.
2. **Confirm** outcome, acceptance metric and its measurement, window, side effects, and the off-switch with the requester.
3. **Options.** Off-switch, native setting, vendor update (firmware, driver, kernel through the package manager), custom workaround; each with trade-off, effort, and reversibility; one **Recommendation**.
4. **Prepare** with [change-procedure-template.md](change-procedure-template.md): target identity (hostname, disk serial), current state captured, backup or snapshot, idempotent scripts with dry-run as the default, the privileged batch, duration, reboot need, and the point of no return.
5. **Test.** Check syntax locally (`bash -n`, `shellcheck` where installed) and exercise the logic against stand-in paths in `.cache/`. Ask the orchestrator for a run on a disposable VM or container with the same OS release: apply twice to prove idempotence, then roll back twice. On the target, only the read-only dry-run.
6. **Hand over** the procedure to the orchestrator for approval; the orchestrator runs the privileged batch and returns the transcript. Classify the change and its window with `change-management`.
7. **Verify** with the same measurement as the baseline, under comparable load and window; read the logs for new errors (`log-analysis`); confirm persistence across reboot where the change must survive one; soak for the agreed period.
8. **Close.** On acceptance, run `close` to remove rollback data and delete snapshots; on failure, roll back and verify the original state. Record the outcome and update the host's runbook (`runbook-writing`).

## Output
The completed [change-procedure-template.md](change-procedure-template.md), plus in the report:

| Step | Command or script mode | Privileged | Reason | Verification | Rollback |
|---|---|---|---|---|---|

## Quality checklist
- [ ] The diagnosis has evidence and High or Medium confidence; the outcome was confirmed with the requester.
- [ ] The off-switch was offered first, and native mechanisms are used.
- [ ] Scripts are idempotent, default to dry-run, and were run twice and rolled back twice on a disposable system.
- [ ] Every privileged command has a reason, an expected effect, and a rollback, in one batch.
- [ ] Disks are addressed by serial and `/dev/disk/by-id/`, re-checked before each step.
- [ ] Verification uses the baseline measurement; rollback restores files and runtime state; close leaves no backup clutter.

## Pitfalls
- Rolling back the file but not the loaded value, so the system stays changed until the next reboot.
- A later-sorting file in a `.d` directory silently overriding the new setting.
- Losing remote access after a network or firewall change with no automatic rollback scheduled.
