---
name: host-diagnostics
description: Diagnose a misbehaving host from live, read-only evidence — system profile, kernel logs, error counters, tests separating hardware from software. Use when a host crashes, freezes, reboots, or shows disk, memory, thermal, or device errors.
---

# Host diagnostics

## Rules
- Probe before advising. Every statement cites the command, its key output, the host, and the time, as local time with its UTC offset and the UTC value beside it (`operating-principles` §9). No generic advice ("update drivers", "reinstall", "check cables") without evidence that points to it.
- Read-only. Commands that need privilege (`smartctl`, `dmidecode`, `dmesg` when `kernel.dmesg_restrict=1`, the full system journal) go to the orchestrator in one batch, each with its reason, run through the method the orchestrator approves. Never present output of a command that was not run.
- Diagnostics that change state or load the device are changes, prepared with `system-change-procedure`: SMART self-tests, `fsck` in repair mode, write-mode `badblocks` (destroys data), stress tests, firmware updates, reboots into diagnostics.
- Identify disks by serial number (and WWN), never by device name. `/dev/sdX`, `/dev/nvmeXnY`, `diskN`, and `PhysicalDriveN` can change across boots and hot-plug; map serial to name in the same step that uses it.
- Treat SMART, NVMe, and EDAC counters as cumulative unless documented otherwise: take two snapshots with power-on hours between them and judge the delta, not the absolute value. A second-hand disk carries its earlier history.
- An overall SMART "PASSED" is not proof of health: in Google's 2007 study of more than 100,000 drives, 36% of failed drives recorded no SMART error except temperature (Wikipedia, "Self-Monitoring, Analysis and Reporting Technology", accessed 2026-11-28).
- Research before experimenting. For an unfamiliar fault, search vendor errata, firmware release notes, and kernel and distribution bug trackers for the exact model, firmware, and kernel version (`desk-research`) before proposing a test or a change. Never guess-and-check on a live system.

## Profile (read-only)
| Area | Linux | macOS | Windows |
|---|---|---|---|
| Identity, OS, kernel | `hostnamectl`, `cat /etc/os-release`, `uname -r`, `cat /proc/cmdline`, `systemd-detect-virt`, `cat /proc/sys/kernel/tainted` | `sw_vers`, `uname -a`, `sysctl kern.boottime` | `Get-ComputerInfo` |
| Boots and shutdowns | `journalctl --list-boots`, `last -x reboot shutdown`, `uptime` | `last reboot`, `pmset -g log` | System log, Kernel-Power event 41 (rebooted without clean shutdown) |
| Hardware, firmware | `lscpu`, `lspci -nn`, `lsusb`, `dmidecode -t system -t bios -t memory` (privileged) | `system_profiler SPHardwareDataType SPMemoryDataType` | `Get-CimInstance Win32_BIOS`, `Win32_PhysicalMemory` |
| Sensors, power | `sensors`, `/sys/class/thermal/thermal_zone*/temp`, CPU frequency in `/sys/devices/system/cpu/cpu*/cpufreq/` | `pmset -g therm` (not on all models), `pmset -g batt` | Vendor tools; `powercfg /batteryreport` |
| Storage map | `lsblk -o NAME,MODEL,SERIAL,WWN,SIZE,TYPE,MOUNTPOINTS`, `ls -l /dev/disk/by-id/`, `findmnt`, `df -hT` | `diskutil list`, `system_profiler SPNVMeDataType SPSerialATADataType` | `Get-PhysicalDisk \| Select FriendlyName,SerialNumber,MediaType,HealthStatus` |
| Storage health | `smartctl -x /dev/disk/by-id/<ID>` (privileged; add `-n standby` to avoid spinning up sleeping disks) | `smartctl` if installed; `diskutil info <disk>` SMART status | `Get-PhysicalDisk \| Get-StorageReliabilityCounter` |
| Network | `ip -br addr`, `ip -s link`, `ethtool <IF>`, `ss -s`, `resolvectl status` | `ifconfig`, `netstat -i`, `scutil --dns` | `Get-NetAdapter`, `Get-NetAdapterStatistics` |
| Kernel and hardware errors | `journalctl -k -b -p warning`, `journalctl -k -b -1` after an unexpected reboot; machine-check, EDAC, PCIe AER, I/O error lines; `/sys/devices/system/edac/mc/mc*/ce_count`, `ue_count` | `log show --last 1d --predicate 'messageType == error'`, panic and crash reports in `/Library/Logs/DiagnosticReports/` | `Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='Microsoft-Windows-WHEA-Logger'}` |
| Recent changes | `/var/log/apt/history.log`, `dnf history`, `rpm -qa --last` | `softwareupdate --history` | `Get-HotFix` |

Save raw output to `.cache/<YYYYMMDD>_<topic>/<host>/` with the command and UTC time; read logs with `log-analysis`.

## Counters: read as deltas
| Counter | Behaviour | Read as |
|---|---|---|
| ATA 5 Reallocated sectors, 187 Reported uncorrectable, 188 Command timeout | Cumulative over the drive's life | Growth between snapshots is a failure indicator; a stable value on an old drive is history |
| ATA 197 Current pending sectors | Gauge; falls when a pending sector is rewritten or remapped | Non-zero now means unreadable sectors now |
| ATA 198 Offline uncorrectable | Vendor-defined: cumulative on some drives, result of the last offline scan on others | Compare snapshots |
| ATA 199 UDMA CRC errors | Cumulative; interface or cable errors, not media | If it stops growing after the cable or port is changed, the link was the cause |
| NVMe Media and data integrity errors | Cumulative over the controller's life | Any growth matters |
| NVMe Error information log entries | Cumulative; can grow from benign platform commands | Low weight alone; read the error log entries |
| NVMe Critical warning, Available spare, Percentage used | Gauges with device thresholds | Compare against the device's threshold |
| EDAC `ce_count`, `ue_count` | Cumulative since the last reset (`seconds_since_reset`) | Rate per day; any uncorrected error is serious |

Raw values and units are vendor-specific; smartctl prints what the firmware reports and does not convert them (smartctl(8), smartmontools 7.5). Backblaze treats attributes 5, 187, 188, 197, and 198 as failure indicators and still saw 23.3% of failed drives without a warning (backblaze.com, "What S.M.A.R.T. Hard Drive Errors Actually Tell Us About Failures", accessed 2026-11-28).

## Hardware or software
| Test (cheapest first) | Points to hardware | Points to software | Cost |
|---|---|---|---|
| Records: machine-check, EDAC, PCIe AER, WHEA, SMART growth | Present and aligned in time with the symptom | Absent across several occurrences | Read-only |
| Correlation | With temperature, load, power events, physical movement | With a package, driver, firmware, or configuration change; reverting removes it | Read-only |
| Scope | One device or slot, any process | One process, service, or user | Read-only |
| Before the OS loads | Fault in POST, firmware setup, or boot loader | Never before the OS | Reboot, physical access |
| Other OS or version (live image, previous kernel, safe mode) | Reproduces | Disappears | Reboot, boot media |
| Vendor diagnostics (Apple Diagnostics, firmware self-test, Memtest86+) | Reports a fault | Passes (weak: a pass does not prove health) | Reboot, 1–8 h |
| Swap one component (cable, port, DIMM slot, power supply) | Fault follows the component | Fault stays | Physical access |

A symptom that reproduces across operating systems or before the OS loads is hardware. Every test that needs a reboot, boot media, or physical access is a request to the orchestrator.

## Procedure
1. **Frame.** Symptom, first and last occurrence with time zone, frequency, last known good, changes since (updates, hardware, configuration, location, power), scope (one host or many).
2. **Profile** the host read-only with the table above; batch the privileged reads into one request.
3. **Read logs** for the current boot and the boot before each unexpected reboot; build the timeline with `log-analysis`.
4. **Storage.** Map serials to devices; take a SMART or NVMe snapshot now and another after a stated interval; check file-system errors and read-only remounts.
5. **Sensors and power.** Temperatures under the failing load, throttling, battery or supply events.
6. **Isolate** hardware from software with the tests above, cheapest and least invasive first; record each prediction and result.
7. **Research** known issues for the exact model, firmware, and kernel (`desk-research`).
8. **Conclude** each finding with confidence; propose options with the plain off-switch first (disable the faulting feature or power state), then firmware or driver update, then replacement, with one **Recommendation**. Any change goes through `system-change-procedure`; a software defect goes to `root-cause-debugging`.

## Output
| # | Finding | Class (hardware / software / unknown) | Evidence (command, key output, time (local, UTC)) | Discriminating test | Confidence | Next step |
|---|---|---|---|---|---|---|

Confidence: **High** — direct evidence plus a discriminating test; **Medium** — consistent evidence, alternatives not excluded; **Low** — inference. Add the host profile, the disk serial map, counter snapshots with their deltas, privileged commands run and by whom, and coverage gaps.

## Quality checklist
- [ ] Every finding cites a command, its output, the host, and its time, local and UTC.
- [ ] Disks are named by serial number, mapped to device names at the time of use.
- [ ] Cumulative counters are judged by delta over a stated interval, not by absolute value.
- [ ] The hardware or software class rests on a discriminating test, not on the symptom alone.
- [ ] Known issues for the exact model, firmware, and kernel were searched before proposing a change.
- [ ] No state was changed; privileged reads were batched with reasons.

## Pitfalls
- Calling a disk failing from a large lifetime counter that has not moved in a year.
- Blaming the newest software change while machine-check records show a hardware fault, or the reverse.
- Reading only the current boot's kernel log after an unexpected reboot, when the evidence is in the previous boot.
