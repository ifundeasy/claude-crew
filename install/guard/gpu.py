#!/usr/bin/env python3
"""gpu: let browser end-to-end runs use the GPU when a probe proves it works, and software rendering otherwise.

    gpu.py probe   [--force] [--dry-run] [--channel NAME] [--playwright PATH] [--mode MODE] [--json]
    gpu.py options [--channel NAME] [--playwright PATH] [--mode MODE] [--json]
    gpu.py util    [--json]

The decision is a measurement, never a hardware list. For each candidate launch configuration, in order, the tool
starts the project's own Playwright Chromium once (a bounded probe, `gpu_probe.mjs`), reads
WEBGL_debug_renderer_info UNMASKED_RENDERER_WEBGL, and accepts the first non-software renderer. SwiftShader, llvmpipe,
softpipe, lavapipe, "Microsoft Basic Render" and anything containing "Software" are rejected (`classify_renderer`).
No GPU, no container passthrough, no Playwright, a broken driver, or a timeout all end in software, never in a failed run.

    probe    run (or reuse) the probe and report: the renderer used, the launch options, every candidate tried.
    options  the same decision, always printed as one JSON object with the launch options to hand to Playwright:
             `channel` (only when set), `args`, `env`; a playwright.config spreads it into `use` / `launchOptions`.
    util     the current GPU utilisation in one line (`gpu 37% (nvidia-smi)` or `not measured`), for a sampler loop.

Mode (`--mode`, else the CLAUDE_CREW_GPU variable; default auto):
    auto  use the GPU when the probe passes, else software, silently (the reason is in the report). A set `CI`
          variable (not empty, `0` or `false`) means software: CI stays on software unless `on` is asked for.
    on    use the GPU when the probe passes; otherwise fail loudly with the reason (exit 4). Nothing is skipped: the
          probe runs even where detection finds no GPU, and in CI.
    off   software; no probe, no cache read.
    anything else: a bad value (exit 5) listing the allowed values.

Candidates (`build_candidates`): Linux tries ANGLE on Vulkan, then ANGLE on GL-EGL, then both again with
--ignore-gpu-blocklist; macOS and Windows try Chromium's own default backend (Metal, D3D11), then the named backend,
then the same with the `chromium` channel (full Chromium in new headless mode). With two or more GPUs the candidates
that select one GPU come first, a discrete GPU is preferred, and a candidate that asks for a discrete GPU is accepted
only when its renderer is discrete. WSL2 adds the Mesa d3d12 driver; a container is tried only when a GPU is passed
through. The first flag set is only `--use-angle=<backend>` and `--enable-gpu-rasterization`: `--enable-features` is
never passed, because Chromium keeps the last `--enable-features` and Playwright already passes its own.

The result is cached in `<project>/.cache/<YYYYMMDD>_gpu-probe/probe-<key id>.json` and used again until the key changes
(OS, CPU architecture, GPU ids and driver, container and passthrough state, browser build, channel, tool schema).
A result is cached when it is a GPU, or when every candidate answered "software"; a timeout or a launch error is
never cached. A cache file is only a name: it holds the candidate's name, never arguments or environment, and those
are rebuilt by `build_candidates` on every read (a name it does not build, a link, a file of another user, or the wrong
types is ignored with a warning and the probe runs again). Every probe runs under a timeout (the smaller of PROBE_TIMEOUT_S and what is left of TOTAL_BUDGET_S) and its process
group is killed on any exit, an interrupt or SIGTERM included.

Exit codes: 0 ok (software included), 2 argparse usage (an unknown flag or subcommand; an older ccrew without this
subcommand and a missing script also exit 2, so a caller must not treat 2 as a bad value), 4 mode `on` and the GPU cannot
be used, 5 a bad CLAUDE_CREW_GPU or --channel value.

Complexity: detection reads O(G) sysfs entries (G = GPUs); the search launches at most C browsers (Linux C <= 4 + 2G, +1 on WSL; macOS and Windows C <= 4, +2 with two GPUs),
each under PROBE_TIMEOUT_S and the remaining search budget; the cache lookup opens at most CACHE_SCAN_LIMIT paths. Space O(C).

Sources (all accessed 2026-12-12; the numbers are the rows of the facts file kept with the change):
  F10 ANGLE backends: chromium ui/gl/gl_switches.cc          F11 GPU switches: chromium gpu/config/gpu_switches.cc
  F12 repeated switches: chromium base/command_line.cc       F15 https://developer.mozilla.org/en-US/docs/Web/API/WEBGL_debug_renderer_info
  F20 https://download.nvidia.com/XFree86/Linux-x86_64/535.98/README/primerenderoffload.html
  F21/F22/F23 https://docs.mesa3d.org/envvars.html , https://docs.mesa3d.org/drivers/d3d12.html
  F30 https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/docker-specialized.html
  F16/F17 measured on x86_64 Linux with an NVIDIA RTX 4060 Ti: `--use-angle=vulkan` alone moves WebGL and Canvas2D
  off SwiftShader; neither `--enable-features=Vulkan`, `--ignore-gpu-blocklist` nor `channel: 'chromium'` was needed.
Standard library only; Python 3.8+.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import hashlib
import json
import os
import platform
import re
import shutil
import signal
import stat
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
PROBE_SCRIPT = HERE / "gpu_probe.mjs"

ENV_MODE = "CLAUDE_CREW_GPU"
MODES = ("auto", "on", "off")
SCHEMA = 2                      # part of the cache key: raise it when the candidate lists or the cache format change
#                                 (2: a record names its candidate; launch options are never read from a file)
LAUNCH_TIMEOUT_MS = 30_000      # Playwright's own launch timeout inside one probe (at most)
LAUNCH_SLACK_MS = 5_000         # left for node start-up and the page between the launch timeout and the probe's
PROBE_TIMEOUT_S = 45            # the whole probe process (node + browser), then it is killed
TOTAL_BUDGET_S = 150            # all probes of one search; resolve, git and detection add < 60 s, under the skill snippet's 240 s
RESOLVE_TIMEOUT_S = 20          # `node gpu_probe.mjs resolve`
TOOL_TIMEOUT_S = 5              # utilisation tools and small detection commands
SYSTEM_PROFILER_TIMEOUT_S = 15
CACHE_SCAN_LIMIT = 30
CACHE_FILE_LIMIT = 256 * 1024   # bytes read from one cache file
CACHE_FOLDER = re.compile(r"^\d{8}_gpu-probe$")  # the `<YYYYMMDD>_<topic>` layout `ccrew cleanup` keeps
KEY_ID = re.compile(r"^[A-Za-z0-9]{1,64}$")     # a cache file is `probe-<key id>.json`: the name is the lookup
EXIT_USAGE = 2          # argparse's own code for a bad flag; also what an older ccrew gives for an unknown `gpu` command
EXIT_BAD_VALUE = 5      # a bad CLAUDE_CREW_GPU or --channel value: its own code, so a caller can fail on it and only on it
EXIT_NO_GPU = 4
EXIT_INTERRUPTED = 130
CHANNEL_NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,30}$")
HEX_ID = re.compile(r"^[0-9a-f]{4}$")
CONTROL = re.compile(r"[\x00-\x1f\x7f]")

# Display-only or fake DRM drivers: a card they own can draw nothing, so it is not a GPU to probe.
# Server and VM display adapters (ast, mgag200, bochs, cirrus, hyperv_drm, qxl) are KMS drivers for a framebuffer: the
# kernel sources describe bochs and cirrus as qemu display devices (search result, 2026-12-12; "no 3D" is UNVERIFIED in a
# primary source). vmwgfx and virtio_gpu are not listed: both can offer 3D through Mesa. The list only avoids launching
# browsers on such machines; a wrong entry costs the GPU on that machine, never a wrong decision (the probe decides).
NON_RENDER_DRIVERS = frozenset({"simpledrm", "simple-framebuffer", "vkms", "vgem", "ast", "mgag200", "bochs", "bochs-drm",
                                "cirrus", "cirrus-qemu", "hyperv_drm", "qxl"})
NVIDIA_VENDOR = "10de"
GPU_ARGS = ("--enable-gpu-rasterization",)           # F11
RELAXED_ARGS = ("--ignore-gpu-blocklist",)           # F11: the second tier, after the strict flags found nothing
HIGH_PERFORMANCE_ARG = "--force-high-performance-gpu"  # F11 lists it; its effect per OS is UNVERIFIED, the probe checks
NVIDIA_OFFLOAD_ENV = {"__NV_PRIME_RENDER_OFFLOAD": "1", "__VK_LAYER_NV_optimus": "NVIDIA_only",
                      "__GLX_VENDOR_LIBRARY_NAME": "nvidia"}  # F20
WSL_MESA_ENV = {"GALLIUM_DRIVER": "d3d12"}           # F24 (secondary source): Mesa's OpenGL driver on /dev/dxg
FULL_CHROMIUM = "chromium"                           # F1: the channel that selects new headless mode
HEADLESS_SHELL = "chromium-headless-shell"           # browsers.json name of Playwright's default headless browser


# --------------------------------------------------------------------------------------------------------------------
# Renderer string -> decision (pure)
# --------------------------------------------------------------------------------------------------------------------

SOFTWARE = re.compile(r"swiftshader|llvmpipe|softpipe|lavapipe|microsoft basic render|software", re.I)
NOT_A_RENDERER = frozenset({"null", "undefined", "none", "unknown", "n/a", "nan", "webgl unavailable"})
VENDORS = (  # first match wins; the label is for display and for the discrete/integrated reading
    ("nvidia", re.compile(r"nvidia|geforce|quadro|tegra", re.I)),
    ("apple", re.compile(r"\bapple\b", re.I)),
    ("amd", re.compile(r"\bamd\b|radeon|\bati\b|advanced micro devices", re.I)),
    ("intel", re.compile(r"intel", re.I)),
    ("arm", re.compile(r"\bmali\b|mali-|\barm\b", re.I)),
    ("qualcomm", re.compile(r"adreno|qualcomm|turnip", re.I)),
    ("imagination", re.compile(r"powervr|imagination", re.I)),
    ("broadcom", re.compile(r"videocore|broadcom|\bv3d\b", re.I)),
)
NVIDIA_SOC = re.compile(r"tegra|orin|xavier|jetson|nvgpu", re.I)
AMD_DISCRETE = re.compile(r"\brx\b|radeon pro|radeon vii|instinct|firepro|radeon r[579]\b", re.I)
AMD_INTEGRATED = re.compile(r"radeon\W*(?:\(tm\)\W*)?graphics|vega|\b\d{3,4}m\b", re.I)
INTEL_ARC_DISCRETE = re.compile(r"\barc\b.*\b[ab]\d{3}\b", re.I)  # Arc A380, B580; "Arc Graphics" alone is an iGPU
SOC_VENDORS = frozenset({"apple", "arm", "qualcomm", "imagination", "broadcom"})


@dataclass(frozen=True)
class Verdict:
    decision: str   # "hardware", "software", or "unusable" (empty, garbage, no string at all)
    vendor: str     # best-effort label, "other" when no pattern matches
    kind: str       # "discrete", "integrated" or "unknown"; only meaningful for "hardware"
    reason: str


def clean(text: Any, limit: int = 200) -> str:
    """A string safe to print: control characters replaced, length capped."""
    return CONTROL.sub("?", str(text))[:limit]


def vendor_of(text: str) -> str:
    for label, pattern in VENDORS:
        if pattern.search(text):
            return label
    return "other"


def kind_of(vendor: str, text: str) -> str:
    if vendor == "nvidia":
        return "integrated" if NVIDIA_SOC.search(text) else "discrete"
    if vendor == "amd":
        if AMD_DISCRETE.search(text):
            return "discrete"
        return "integrated" if AMD_INTEGRATED.search(text) else "unknown"
    if vendor == "intel":
        return "discrete" if INTEL_ARC_DISCRETE.search(text) else "integrated"
    if vendor in SOC_VENDORS:
        return "integrated"
    return "unknown"


def classify_renderer(renderer: Any) -> Verdict:
    """Map a WebGL UNMASKED_RENDERER string to a decision. Only a non-software string is `hardware`.

    No list of GPU models decides anything: a string is rejected when it names a software rasteriser or is not a
    renderer at all, and accepted otherwise. The vendor and the discrete/integrated reading only order the choice
    between two working GPUs. O(len(renderer)).
    """
    if not isinstance(renderer, str):
        return Verdict("unusable", "other", "unknown", "no renderer string")
    text = renderer.strip()
    if len(text) < 3 or not re.search(r"[A-Za-z]", text) or text.lower() in NOT_A_RENDERER:
        return Verdict("unusable", "other", "unknown", f"not a renderer string: {clean(text, 40)!r}")
    found = SOFTWARE.search(text)
    if found:
        return Verdict("software", "other", "unknown", f"software renderer ({found.group(0).lower()})")
    vendor = vendor_of(text)
    return Verdict("hardware", vendor, kind_of(vendor, text), "hardware renderer")


# --------------------------------------------------------------------------------------------------------------------
# Detection (reads the machine through System, so tests can substitute it)
# --------------------------------------------------------------------------------------------------------------------

class System:
    """Everything detection and the probe read from the machine, in one place."""

    def __init__(self, env: Optional[Dict[str, str]] = None):
        self.env = dict(os.environ) if env is None else env

    def os_name(self) -> str:
        return platform.system().lower()  # linux, darwin, windows

    def machine(self) -> str:
        return platform.machine().lower()

    def release(self) -> str:
        return platform.release()

    def mac_version(self) -> str:
        return platform.mac_ver()[0]

    def euid(self) -> int:
        return os.geteuid() if hasattr(os, "geteuid") else -1

    def exists(self, path: str) -> bool:
        return os.path.exists(path)

    def read(self, path: str, limit: int = 65536) -> Optional[str]:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                return fh.read(limit)
        except OSError:
            return None

    def listdir(self, path: str) -> List[str]:
        try:
            return sorted(os.listdir(path))
        except OSError:
            return []

    def link_name(self, path: str) -> Optional[str]:
        try:
            return os.path.basename(os.readlink(path))
        except OSError:
            return None

    def which(self, name: str) -> Optional[str]:
        return shutil.which(name)

    def run(self, argv: Sequence[str], timeout: float = TOOL_TIMEOUT_S) -> Optional[str]:
        """stdout of a small tool, or None on any failure (missing, non-zero exit, timeout). A timed-out tool
        that already printed something still returns it: streaming tools are stopped on purpose."""
        try:
            out = subprocess.run(list(argv), capture_output=True, text=True, timeout=timeout, errors="replace")
            return out.stdout if out.returncode == 0 else None
        except subprocess.TimeoutExpired as exc:
            text = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else exc.stdout
            return text or None
        except (OSError, subprocess.SubprocessError):
            return None


@dataclass(frozen=True)
class Gpu:
    vendor: str    # PCI vendor id ("10de"), "soc" for a platform device, or the vendor name on macOS and Windows
    device: str    # PCI device id, the driver name for a SoC GPU, or the model name
    driver: str


@dataclass
class Host:
    os: str
    arch: str
    gpus: Tuple[Gpu, ...]
    driver_version: str
    container: bool
    wsl: bool
    dri_render: bool    # a /dev/dri/renderD* node exists (Mesa path into a container)
    nvidia_dev: bool    # /dev/nvidiactl exists (NVIDIA path into a container)
    dxg: bool           # /dev/dxg exists (WSL2 GPU paravirtualisation)
    nvidia_caps: str    # NVIDIA_DRIVER_CAPABILITIES as the process sees it, "" when unset

    @property
    def hybrid(self) -> bool:
        return len(self.gpus) >= 2


def normalise_arch(machine: str) -> str:
    machine = machine.lower()
    if machine in ("x86_64", "amd64", "x64"):
        return "x86_64"
    if machine in ("arm64", "aarch64"):
        return "arm64"
    return machine or "unknown"


def hex_id(text: Optional[str]) -> str:
    value = (text or "").strip().lower()
    value = value[2:] if value.startswith("0x") else value
    return value if HEX_ID.match(value) else ""


def linux_gpus(system: System) -> List[Gpu]:
    gpus: List[Gpu] = []
    for entry in system.listdir("/sys/class/drm"):
        if not re.fullmatch(r"card\d+", entry):
            continue
        base = f"/sys/class/drm/{entry}/device"
        driver = system.link_name(f"{base}/driver") or ""
        if not driver or driver in NON_RENDER_DRIVERS:
            continue
        vendor, device = hex_id(system.read(f"{base}/vendor")), hex_id(system.read(f"{base}/device"))
        gpu = Gpu(vendor, device, driver) if vendor else Gpu("soc", driver, driver)
        if gpu not in gpus:
            gpus.append(gpu)
    return gpus


def nvidia_driver_version(system: System) -> str:
    text = system.read("/proc/driver/nvidia/version") or ""
    # Observed 2026-12-12: "NVRM version: NVIDIA UNIX Open Kernel Module for x86_64  595.112.07  Release Build ..."
    found = re.search(r"Kernel Module(?: for \S+)?\s+(\d+(?:\.\d+)+)", text)
    if found:
        return found.group(1)
    out = system.run(["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader,nounits"]) if \
        system.which("nvidia-smi") else None
    line = (out or "").strip().splitlines()[:1]
    return line[0].strip() if line and re.fullmatch(r"\d+(?:\.\d+)+", line[0].strip()) else ""


def detect_linux(system: System) -> Tuple[List[Gpu], str]:
    gpus = linux_gpus(system)
    nvidia_present = system.exists("/proc/driver/nvidia/version") or system.exists("/dev/nvidiactl")
    if nvidia_present and not any(g.vendor == NVIDIA_VENDOR for g in gpus):
        gpus.append(Gpu(NVIDIA_VENDOR, "", "nvidia"))  # a driver with no DRM card still serves Vulkan
    driver = nvidia_driver_version(system) if any(g.vendor == NVIDIA_VENDOR for g in gpus) else ""
    return gpus, driver or f"kernel {system.release()}"


def parse_system_profiler(text: Optional[str]) -> List[Gpu]:
    """GPUs from `system_profiler SPDisplaysDataType -json`. The key names are inferred (facts F46: UNVERIFIED)."""
    try:
        data = json.loads(text or "{}")
    except ValueError:
        return []
    items = (data.get("SPDisplaysDataType") or []) if isinstance(data, dict) else []
    gpus: List[Gpu] = []
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict):
            continue
        model = str(item.get("sppci_model") or item.get("_name") or "").strip()
        vendor = str(item.get("spdisplays_vendor") or item.get("sppci_vendor") or vendor_of(model)).strip().lower()
        if model:
            gpus.append(Gpu(vendor or "other", model, "metal"))
    return gpus


def parse_win32_video(text: Optional[str]) -> Tuple[List[Gpu], str]:
    """GPUs and the first driver version from `Get-CimInstance Win32_VideoController | ConvertTo-Json` (F45)."""
    try:
        data = json.loads(text or "null")
    except ValueError:
        return [], ""
    rows = data if isinstance(data, list) else [data] if isinstance(data, dict) else []
    gpus: List[Gpu] = []
    version = ""
    for row in rows:
        if not isinstance(row, dict):
            continue
        name = str(row.get("Name") or "")
        if re.search(r"microsoft (basic|remote|hyper-v)", name, re.I):
            continue  # a software or virtual adapter
        pnp = str(row.get("PNPDeviceID") or "")
        ven, dev = re.search(r"VEN_([0-9A-F]{4})", pnp, re.I), re.search(r"DEV_([0-9A-F]{4})", pnp, re.I)
        gpus.append(Gpu(ven.group(1).lower() if ven else vendor_of(name), dev.group(1).lower() if dev else name, "d3d11"))
        version = version or str(row.get("DriverVersion") or "")
    return gpus, version


def detect_host(system: System) -> Host:
    os_name = system.os_name()
    env = system.env
    release = (system.read("/proc/sys/kernel/osrelease") or "") if os_name == "linux" else ""
    wsl = os_name == "linux" and ("microsoft" in release.lower() or bool(env.get("WSL_DISTRO_NAME")))  # F33
    container = os_name == "linux" and (
        system.exists("/.dockerenv") or system.exists("/run/.containerenv") or bool(env.get("container"))
        or system.exists("/run/host/container-manager"))  # F31
    gpus: List[Gpu] = []
    driver = ""
    if os_name == "linux":
        gpus, driver = detect_linux(system)
    elif os_name == "darwin":
        gpus = parse_system_profiler(system.run(["system_profiler", "SPDisplaysDataType", "-json"],
                                                SYSTEM_PROFILER_TIMEOUT_S))
        driver = f"macOS {system.mac_version()}"
    elif os_name == "windows":
        gpus, driver = parse_win32_video(system.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command",
             "Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion,PNPDeviceID | ConvertTo-Json -Compress"],
            SYSTEM_PROFILER_TIMEOUT_S))
    dri_render = os_name == "linux" and any(n.startswith("renderD") for n in system.listdir("/dev/dri"))
    return Host(os=os_name, arch=normalise_arch(system.machine()), gpus=tuple(gpus), driver_version=driver,
                container=container, wsl=wsl, dri_render=dri_render,
                nvidia_dev=os_name == "linux" and system.exists("/dev/nvidiactl"),
                dxg=os_name == "linux" and system.exists("/dev/dxg"),
                nvidia_caps=env.get("NVIDIA_DRIVER_CAPABILITIES", ""))


def gpu_reachable(host: Host) -> Tuple[bool, str]:
    """Whether a GPU can be there at all (the cheap gate before any probe), with the reason when it cannot."""
    if host.os != "linux":
        return True, ""
    if host.wsl and not host.dxg:
        return False, "WSL without /dev/dxg (WSL1, or no Windows GPU driver for WSL2): no GPU is exposed"
    if host.container and not (host.dri_render or host.nvidia_dev or host.dxg):
        return False, ("container without GPU passthrough (no /dev/dri render node, no /dev/nvidiactl, no /dev/dxg): "
                       "pass --device /dev/dri for Mesa, or --gpus all with NVIDIA_DRIVER_CAPABILITIES including "
                       "graphics for NVIDIA")
    if host.container:
        return True, ""
    if not (host.gpus or host.dxg):  # a render node alone proves nothing: display-only drivers can have one
        return False, "no GPU found (no DRM card with a rendering driver, no NVIDIA driver, no /dev/dxg)"
    return True, ""


def container_hint(host: Host) -> str:
    """Why a probe in a container may have failed even though a device is passed through (F30)."""
    if not (host.container and host.nvidia_dev):
        return ""
    caps = {c.strip() for c in host.nvidia_caps.split(",") if c.strip()}
    if caps & {"graphics", "display", "all"}:
        return ""
    shown = host.nvidia_caps or "unset (the toolkit default is utility,compute)"
    return f"NVIDIA_DRIVER_CAPABILITIES is {shown}: OpenGL, EGL and Vulkan need the graphics capability"


# --------------------------------------------------------------------------------------------------------------------
# Candidates (pure)
# --------------------------------------------------------------------------------------------------------------------

@dataclass
class Candidate:
    name: str
    channel: Optional[str]
    args: List[str]
    env: Dict[str, str]
    want: str = "any"   # "discrete": accept only a discrete renderer; "any": the first hardware renderer


def angle_args(backend: str, relaxed: bool = False) -> List[str]:
    return ([f"--use-angle={backend}"] if backend else []) + list(GPU_ARGS) + (list(RELAXED_ARGS) if relaxed else [])


def select_gpu_env(gpu: Gpu) -> Dict[str, str]:
    """Environment that makes the driver stack prefer this GPU (F20, F21, F22); {} when no verified knob applies."""
    if gpu.vendor == NVIDIA_VENDOR:
        return dict(NVIDIA_OFFLOAD_ENV)
    if HEX_ID.match(gpu.vendor) and HEX_ID.match(gpu.device):
        ids = f"{gpu.vendor}:{gpu.device}"
        return {"DRI_PRIME": ids, "MESA_VK_DEVICE_SELECT": ids}
    return {}


def linux_candidates(host: Host, channel: Optional[str]) -> List[Candidate]:
    backends = ("vulkan", "gl-egl")
    found: List[Candidate] = []
    if host.hybrid:
        for backend in backends:
            for gpu in sorted(host.gpus, key=lambda g: (g.vendor != NVIDIA_VENDOR, g.vendor, g.device)):
                env = select_gpu_env(gpu)
                if env:
                    label = f"{gpu.vendor}:{gpu.device}" if gpu.device else gpu.vendor
                    found.append(Candidate(f"{backend}, select {label}", channel, angle_args(backend), env, "discrete"))
    for backend in backends:
        found.append(Candidate(backend, channel, angle_args(backend), {}))
    if host.wsl:
        found.append(Candidate("gl-egl, Mesa d3d12", channel, angle_args("gl-egl"), dict(WSL_MESA_ENV)))
    for backend in backends:
        found.append(Candidate(f"{backend}, blocklist override", channel, angle_args(backend, True), {}))
    return found


def desktop_candidates(host: Host, channel: Optional[str]) -> List[Candidate]:
    """macOS (Metal) and Windows (D3D11): Chromium's own default backend first, then the named one; with no channel
    given, the same two again on the full Chromium build (F18: the headless shell may stay on SwiftShader)."""
    named = "metal" if host.os == "darwin" else "d3d11"
    channels = [channel] if channel else [None, FULL_CHROMIUM]
    found: List[Candidate] = []
    if host.hybrid:
        for ch in channels:
            found.append(Candidate(f"default backend, high-performance GPU{_on(ch)}", ch,
                                   angle_args("") + [HIGH_PERFORMANCE_ARG], {}, "discrete"))
    for ch in channels:
        found.append(Candidate(f"default backend{_on(ch)}", ch, angle_args(""), {}))
        found.append(Candidate(f"{named}{_on(ch)}", ch, angle_args(named), {}))
    return found


def _on(channel: Optional[str]) -> str:
    return f" on {channel}" if channel else ""


def build_candidates(host: Host, channel: Optional[str] = None) -> List[Candidate]:
    """The ordered launch configurations to probe: discrete before integrated, hardware before relaxed flags."""
    if host.os == "linux":
        return linux_candidates(host, channel)
    if host.os in ("darwin", "windows"):
        return desktop_candidates(host, channel)
    return []


# --------------------------------------------------------------------------------------------------------------------
# Probing and choosing
# --------------------------------------------------------------------------------------------------------------------

@dataclass
class Attempt:
    name: str
    decision: str            # "hardware" (accepted), "rejected" (hardware but not what was asked), "software",
    #                          "unusable", "error", "skipped"
    renderer: str = ""
    reason: str = ""
    ms: int = 0
    definite: bool = True    # False for a timeout, a launch error, or a skipped candidate: nothing was learned


@dataclass
class Selection:
    chosen: Optional[Candidate]
    renderer: str
    verdict: Optional[Verdict]
    browser: str
    attempts: List[Attempt] = field(default_factory=list)


Runner = Callable[[Candidate, float], Dict[str, Any]]   # (candidate, timeout in seconds) -> probe answer


def choose(candidates: Sequence[Candidate], runner: Runner, budget_s: float = TOTAL_BUDGET_S,
           clock: Callable[[], float] = time.monotonic) -> Selection:
    """Probe candidates in order and return the first that passes; the rest are not launched. Each probe gets
    min(PROBE_TIMEOUT_S, what is left of budget_s), so the whole search never exceeds budget_s. O(C) launches."""
    started = clock()
    attempts: List[Attempt] = []
    for cand in candidates:
        remaining = budget_s - (clock() - started)
        if remaining <= 0:
            attempts.append(Attempt(cand.name, "skipped", reason=f"search budget of {budget_s:g} s used", definite=False))
            continue
        t0 = clock()
        result = runner(cand, min(PROBE_TIMEOUT_S, remaining))
        ms = int((clock() - t0) * 1000)
        if result.get("error"):
            attempts.append(Attempt(cand.name, "error", reason=clean(result["error"]), ms=ms, definite=False))
            continue
        renderer = result.get("renderer")
        verdict = classify_renderer(renderer)
        shown = clean(renderer) if isinstance(renderer, str) else ""
        if verdict.decision != "hardware":
            attempts.append(Attempt(cand.name, verdict.decision, shown, verdict.reason, ms))
        elif cand.want == "discrete" and verdict.kind != "discrete":
            attempts.append(Attempt(cand.name, "rejected", shown, f"asked for a discrete GPU, got {verdict.kind}", ms))
        else:
            attempts.append(Attempt(cand.name, "hardware", shown, verdict.reason, ms))
            return Selection(cand, shown, verdict, clean(result.get("browser", "")), attempts)
    return Selection(None, "", None, "", attempts)


def probe_runner(node: str, package_dir: str, env: Dict[str, str]) -> Runner:
    """A Runner that launches `node gpu_probe.mjs probe` for a candidate, bounded by the timeout it is given."""
    def run(cand: Candidate, timeout_s: float) -> Dict[str, Any]:
        launch_ms = int(max(1000, min(LAUNCH_TIMEOUT_MS, timeout_s * 1000 - LAUNCH_SLACK_MS)))
        config = {"args": cand.args, "timeoutMs": launch_ms}
        if cand.channel:
            config["channel"] = cand.channel
        child_env = dict(env)
        child_env.update(cand.env)
        out = run_bounded([node, str(PROBE_SCRIPT), "probe", package_dir, json.dumps(config)], child_env, timeout_s)
        return parse_probe_output(out)
    return run


def run_bounded(argv: Sequence[str], env: Dict[str, str], timeout_s: float) -> Tuple[Optional[str], str]:
    """Run to completion under a timeout and kill the whole process group on expiry (the browser is a child).
    Returns (stdout, error): stdout is None when the process timed out or could not start."""
    kwargs: Dict[str, Any] = {"stdout": subprocess.PIPE, "stderr": subprocess.PIPE, "env": env, "text": True,
                              "errors": "replace"}
    if os.name != "nt":
        kwargs["start_new_session"] = True
    try:
        proc = subprocess.Popen(list(argv), **kwargs)
    except OSError as exc:
        return None, f"cannot start {argv[0]}: {exc.strerror or exc}"
    try:
        stdout, stderr = proc.communicate(timeout=timeout_s)
        return stdout, clean(stderr.strip().splitlines()[-1]) if stderr.strip() else ""
    except subprocess.TimeoutExpired:
        kill_tree(proc)
        try:
            proc.communicate(timeout=5)
        except (subprocess.TimeoutExpired, OSError):
            pass
        return None, f"timeout after {timeout_s:g} s"
    except BaseException:  # KeyboardInterrupt, SystemExit, the SIGTERM handler: never leave node and Chromium behind
        kill_tree(proc)
        try:
            proc.wait(timeout=5)
        except (subprocess.TimeoutExpired, OSError):
            pass
        raise


@contextlib.contextmanager
def sigterm_raises() -> Iterator[None]:
    """Turn SIGTERM into KeyboardInterrupt while a probe runs, so `run_bounded` can kill the browser first."""
    if threading.current_thread() is not threading.main_thread() or not hasattr(signal, "SIGTERM"):
        yield
        return

    def handler(signum: int, frame: Any) -> None:
        raise KeyboardInterrupt(f"terminated by signal {signum}")

    previous = signal.signal(signal.SIGTERM, handler)
    try:
        yield
    finally:
        signal.signal(signal.SIGTERM, previous)


def kill_tree(proc: "subprocess.Popen[str]") -> None:
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True, timeout=10)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except (OSError, subprocess.SubprocessError):
        proc.kill()


def parse_probe_output(out: Tuple[Optional[str], str]) -> Dict[str, Any]:
    stdout, error = out
    if stdout is None:
        return {"error": error}
    for line in reversed(stdout.strip().splitlines()):
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if isinstance(data, dict):
            return data
    return {"error": error or "the probe printed no result"}


# --------------------------------------------------------------------------------------------------------------------
# Playwright, project, cache key and cache
# --------------------------------------------------------------------------------------------------------------------

def project_root(cwd: Path) -> Path:
    try:
        out = subprocess.run(["git", "-C", str(cwd), "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                             timeout=5)
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    return cwd


@dataclass
class Playwright:
    dir: str
    core_dir: str
    version: str


def locate_playwright(node: str, cwd: Path, explicit: Optional[str], env: Dict[str, str]) -> Tuple[Optional[Playwright], str]:
    argv = [node, str(PROBE_SCRIPT), "resolve"] + ([explicit] if explicit else [])
    try:
        out = subprocess.run(argv, capture_output=True, text=True, timeout=RESOLVE_TIMEOUT_S, cwd=str(cwd), env=env,
                             errors="replace").stdout
    except (OSError, subprocess.SubprocessError) as exc:
        return None, f"cannot run node: {clean(exc)}"
    data = parse_probe_output((out, ""))
    if data.get("error") or not data.get("dir"):
        return None, clean(data.get("error") or "Playwright was not found")
    return Playwright(str(data["dir"]), str(data.get("coreDir") or data["dir"]), str(data.get("version", ""))), ""


def browser_identity(pw: Playwright, channel: Optional[str], read: Callable[[str], Optional[str]]) -> Dict[str, str]:
    """The browser build the probe will start: Playwright's revision for the default shell and the `chromium`
    channel; a branded channel (chrome, msedge) is not in browsers.json, so only its name and Playwright's version count."""
    wanted = HEADLESS_SHELL if not channel else FULL_CHROMIUM if channel == FULL_CHROMIUM else ""
    revision, version = "", ""
    if wanted:
        try:
            for entry in json.loads(read(os.path.join(pw.core_dir, "browsers.json")) or "{}").get("browsers", []):
                if entry.get("name") == wanted:
                    revision, version = str(entry.get("revision", "")), str(entry.get("browserVersion", ""))
        except (ValueError, AttributeError):
            pass
    return {"channel": channel or "headless-shell", "revision": revision or "unknown", "version": version,
            "playwright": pw.version}


def cache_key(host: Host, browser: Dict[str, str]) -> Dict[str, Any]:
    return {"schema": SCHEMA, "os": host.os, "arch": host.arch,
            "gpus": sorted([g.vendor, g.device, g.driver] for g in host.gpus), "driver": host.driver_version,
            "container": host.container, "wsl": host.wsl,
            "passthrough": [host.dri_render, host.nvidia_dev, host.dxg], "browser": browser}


def key_id(key: Dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(key, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()[:16]


def real_dir(path: Path) -> bool:
    """A directory that is not a symlink: the cache never follows a link out of the project."""
    try:
        return path.is_dir() and not path.is_symlink()
    except OSError:
        return False


def read_cache_file(folder: Path, path: Path) -> Tuple[Optional[Dict[str, Any]], str]:
    """(record, problem). The file must be a regular file, not a link, owned by the current user, in a folder that is
    also a real folder owned by the current user: a repository or another account can plant a file in `.cache/`, and
    what it holds becomes browser launch options."""
    try:
        if not real_dir(folder) or (hasattr(os, "geteuid") and os.lstat(folder).st_uid != os.geteuid()):
            return None, "its folder is a link or belongs to another user"
        # O_NONBLOCK: opening a planted FIFO would otherwise wait for a writer for ever; the type is checked below
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    except OSError:
        return None, "not readable, or a link"
    with os.fdopen(fd, "r", encoding="utf-8", errors="replace") as fh:
        info = os.fstat(fh.fileno())
        if not stat.S_ISREG(info.st_mode):
            return None, "not a regular file"
        if hasattr(os, "geteuid") and info.st_uid != os.geteuid():
            return None, "owned by another user"
        try:
            record = json.loads(fh.read(CACHE_FILE_LIMIT))
        except ValueError:
            return None, "not valid JSON"
    return (record, "") if isinstance(record, dict) else (None, "not a JSON object")


def candidate_named(record: Dict[str, Any], candidates: Sequence[Candidate]) -> Optional[Candidate]:
    """The candidate a record names, rebuilt by `build_candidates` for this host and channel (None when unknown)."""
    name = record.get("candidate")
    if not isinstance(name, str):
        return None
    return next((c for c in candidates if c.name == name), None)


def record_problem(record: Dict[str, Any], candidates: Sequence[Candidate]) -> str:
    """Why a cached record must not be used, or "" when it is safe. Launch options are never read from the file: a
    record only names a candidate, and the arguments, environment and channel come from `build_candidates` for this
    host and channel right now. That function is the one producer, so a planted `--renderer-cmd-prefix=...`,
    `LD_PRELOAD`, `NODE_OPTIONS`, a branded channel, or a name it does not build, cannot reach the browser. O(C)."""
    if not isinstance(record.get("gpu"), bool):
        return "its `gpu` field is not a boolean"
    for field_name in ("reason", "renderer", "kind", "vendor", "browser"):
        if not isinstance(record.get(field_name, ""), str):
            return f"its `{field_name}` field is not text"
    if not isinstance(record.get("attempts", []), list):
        return "its `attempts` field is not a list"
    if record["gpu"] and candidate_named(record, candidates) is None:
        return "it names a launch configuration this tool does not build for this machine"
    return ""


def cache_name(key: str) -> str:
    return f"probe-{key}.json"


def folder_date(name: str) -> Optional[datetime.date]:
    try:
        return datetime.datetime.strptime(name[:8], "%Y%m%d").date()
    except ValueError:
        return None


def find_cache(root: Path, wanted: str, check: Optional[Callable[[Dict[str, Any]], str]] = None,
               rejected: Optional[List[str]] = None, today: Optional[datetime.date] = None) -> Optional[Dict[str, Any]]:
    """The newest valid cache record for key id `wanted`: the file `probe-<wanted>.json` in the newest
    `<root>/.cache/<YYYYMMDD>_gpu-probe/` folder that holds one. Folders dated after tomorrow are skipped (a clone can
    carry a folder named 99991231 that would outrank every real one). A file that fails `read_cache_file`, or a
    record for which `check` returns a problem, is skipped and described in `rejected`, and the search goes on.
    Touching the file on a hit keeps `ccrew cleanup` (which removes scratch untouched for 7 days) from dropping a
    live cache. O(F) for F folders, at most CACHE_SCAN_LIMIT."""
    base = root / ".cache"
    if not KEY_ID.match(wanted) or not real_dir(base):
        return None
    latest = (today or datetime.date.today()) + datetime.timedelta(days=1)
    try:
        names = [n for n in os.listdir(base) if CACHE_FOLDER.match(n)]
    except OSError:
        return None
    dated = sorted((n for n in names if (folder_date(n) or latest + datetime.timedelta(days=1)) <= latest), reverse=True)
    for name in dated[:CACHE_SCAN_LIMIT]:
        folder, path = base / name, base / name / cache_name(wanted)
        if not os.path.lexists(path):
            continue
        record, problem = read_cache_file(folder, path)
        if record is not None:
            if record.get("schema") != SCHEMA or record.get("key_id") != wanted:
                continue
            problem = check(record) if check else ""
        if problem:
            if rejected is not None:
                rejected.append(f"{path}: {problem}")
            continue
        try:
            os.utime(path)
        except OSError:
            pass
        record["path"] = str(path)
        return record
    return None


def store_cache(root: Path, record: Dict[str, Any], today: datetime.date) -> Optional[Path]:
    key = record.get("key_id")
    base = root / ".cache"
    folder = base / f"{today:%Y%m%d}_gpu-probe"
    if not isinstance(key, str) or not KEY_ID.match(key):
        return None
    try:
        if base.is_symlink() or folder.is_symlink():
            return None
        folder.mkdir(parents=True, exist_ok=True)
        tmp = folder / f"{cache_name(key)}.{os.getpid()}.tmp"
        tmp.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(tmp, folder / cache_name(key))
        return folder / cache_name(key)
    except OSError:
        return None


def cache_ignored(root: Path) -> Optional[bool]:
    """False when `.cache/` is inside a git work tree that does not ignore it; None when git cannot say."""
    try:
        rc = subprocess.run(["git", "-C", str(root), "check-ignore", "-q", ".cache/x"], capture_output=True,
                            timeout=5).returncode
    except (OSError, subprocess.SubprocessError):
        return None
    return {0: True, 1: False}.get(rc)


# --------------------------------------------------------------------------------------------------------------------
# Resolution: mode, gate, cache, probe
# --------------------------------------------------------------------------------------------------------------------

@dataclass
class Result:
    mode: str
    gpu: bool
    source: str                 # off, unreachable, no-playwright, cache, probe, dry-run
    reason: str
    renderer: str = ""
    kind: str = ""
    vendor: str = ""
    channel: Optional[str] = None
    args: List[str] = field(default_factory=list)
    env: Dict[str, str] = field(default_factory=dict)
    key: str = ""
    host: Optional[Host] = None
    attempts: List[Attempt] = field(default_factory=list)
    candidates: List[Candidate] = field(default_factory=list)
    cache_path: str = ""
    notes: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)   # printed to stderr by main
    browser: str = ""

    @property
    def failed(self) -> bool:
        """Mode `on` that ended without a GPU."""
        return self.mode == "on" and not self.gpu


@dataclass
class Context:
    system: System
    cwd: Path
    channel: Optional[str] = None
    playwright: Optional[str] = None
    node: Optional[str] = None
    today: Callable[[], datetime.date] = datetime.date.today
    runner_factory: Optional[Callable[[Playwright, Dict[str, str]], Runner]] = None
    finder: Callable[..., Tuple[Optional[Playwright], str]] = locate_playwright
    clock: Callable[[], float] = time.monotonic


def parse_mode(value: Optional[str]) -> str:
    """auto when unset or empty; ValueError for anything that is not auto, on or off (case-insensitive)."""
    text = (value or "").strip().lower()
    if not text:
        return "auto"
    if text not in MODES:
        raise ValueError(f"{ENV_MODE}={clean(value, 40)!r} is not one of {', '.join(MODES)}")
    return text


def software(mode: str, source: str, reason: str, ctx: Context, **extra: Any) -> Result:
    return Result(mode=mode, gpu=False, source=source, reason=reason, channel=ctx.channel, **extra)


def from_record(record: Dict[str, Any], mode: str, source: str, ctx: Context, cand: Optional[Candidate] = None,
                **extra: Any) -> Result:
    """A Result from a record. The launch options come from `cand` (built by this tool), never from the record."""
    reason = clean(record.get("reason") or "no GPU renderer passed", 600)
    if record.get("gpu") is True and cand is not None:
        return Result(mode=mode, gpu=True, source=source, reason=reason, renderer=clean(record.get("renderer", "")),
                      kind=clean(record.get("kind", ""), 20), vendor=clean(record.get("vendor", ""), 20), channel=cand.channel,
                      args=list(cand.args), env=dict(cand.env), attempts=attempts_from(record),
                      browser=clean(record.get("browser", "")), **extra)
    return Result(mode=mode, gpu=False, source=source, reason=reason, channel=ctx.channel,
                  attempts=attempts_from(record), **extra)


def attempts_from(record: Dict[str, Any]) -> List[Attempt]:
    rows = []
    for row in record.get("attempts") or []:
        if isinstance(row, dict) and row.get("name"):
            ms = row.get("ms")
            rows.append(Attempt(clean(row["name"]), clean(row.get("decision", ""), 20), clean(row.get("renderer", "")),
                                clean(row.get("reason", ""), 300), ms if isinstance(ms, int) and ms >= 0 else 0,
                                bool(row.get("definite", True))))
    return rows


def to_record(sel: Selection, key: Dict[str, Any], kid: str, ctx: Context, reason: str) -> Dict[str, Any]:
    cand = sel.chosen
    return {"schema": SCHEMA, "key_id": kid, "key": key,
            "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "gpu": cand is not None, "reason": reason, "renderer": sel.renderer, "browser": sel.browser,
            "kind": sel.verdict.kind if sel.verdict else "", "vendor": sel.verdict.vendor if sel.verdict else "",
            "candidate": cand.name if cand else None,
            "attempts": [vars(a) for a in sel.attempts]}


def summarise_failure(sel: Selection, host: Host) -> str:
    seen = [a for a in sel.attempts if a.decision != "skipped"]
    parts = [f"{a.name}: {a.reason or a.decision}" for a in seen[:4]]
    hint = container_hint(host)
    text = f"no candidate passed the probe ({len(seen)} tried; " + "; ".join(parts) + (", ..." if len(seen) > 4 else "") + ")"
    return text + (f". {hint}" if hint else "")


def ci_detected(env: Dict[str, str]) -> bool:
    """CI is set to anything but empty, 0 or false (any case): GitHub Actions, GitLab CI and most runners set CI=true."""
    return (env.get("CI") or "").strip().lower() not in ("", "0", "false")


def resolve(ctx: Context, mode: str, force: bool = False, dry_run: bool = False) -> Result:
    """The one decision: mode, then reachability, then cache, then probe. Never raises for a missing or broken GPU."""
    if mode == "off":
        return software(mode, "off", f"{ENV_MODE}=off (or --mode off): software rendering, nothing probed", ctx)
    if mode == "auto" and not dry_run and ci_detected(ctx.system.env):
        return software(mode, "ci", f"CI is set: software rendering; {ENV_MODE}=on probes anyway", ctx)
    host = detect_host(ctx.system)
    reachable, why = gpu_reachable(host)
    if not reachable and mode != "on":
        return software(mode, "unreachable", why, ctx, host=host)
    node = ctx.node or ctx.system.which("node")
    if not node:
        return software(mode, "no-playwright", "node is not on PATH, so no browser can be probed", ctx, host=host)
    env = dict(ctx.system.env)
    pw, err = ctx.finder(node, ctx.cwd, ctx.playwright, env)
    if pw is None:
        return software(mode, "no-playwright", f"Playwright not found: {err}", ctx, host=host)
    browser = browser_identity(pw, ctx.channel, ctx.system.read)
    key = cache_key(host, browser)
    kid = key_id(key)
    cands = build_candidates(host, ctx.channel)
    root = project_root(ctx.cwd)
    if dry_run:
        return software(mode, "dry-run", "nothing launched: the candidates below would be tried in this order", ctx,
                        host=host, key=kid, candidates=cands)
    warnings: List[str] = []
    if not force:
        refused: List[str] = []
        hit = find_cache(root, kid, lambda r: record_problem(r, cands), refused, ctx.today())
        warnings += [f"ignoring a cached probe result, probing again: {clean(r, 400)}" for r in refused]
        if hit:
            return from_record(hit, mode, "cache", ctx, candidate_named(hit, cands), host=host, key=kid,
                               cache_path=hit.get("path", ""), warnings=warnings)
    runner = ctx.runner_factory(pw, env) if ctx.runner_factory else probe_runner(node, pw.dir, env)
    sel = choose(cands, runner, clock=ctx.clock)
    reason = "hardware renderer passed the probe" if sel.chosen else summarise_failure(sel, host)
    record = to_record(sel, key, kid, ctx, reason)
    notes: List[str] = []
    if sel.chosen or (sel.attempts and all(a.definite for a in sel.attempts)):
        stored = store_cache(root, record, ctx.today())
        if stored is None:
            notes.append("the result could not be cached (no writable .cache/)")
        elif cache_ignored(root) is False:
            notes.append(".cache/ is not git-ignored here: add `.cache/` to .gitignore")
        record["path"] = str(stored or "")
    return from_record(record, mode, "probe", ctx, sel.chosen, host=host, key=kid, cache_path=record.get("path", ""),
                       notes=notes, warnings=warnings)


# --------------------------------------------------------------------------------------------------------------------
# Report and options
# --------------------------------------------------------------------------------------------------------------------

def options_json(res: Result) -> Dict[str, Any]:
    """What a playwright.config spreads: channel (only when set), args, env; plus the decision for the report."""
    out: Dict[str, Any] = {"gpu": res.gpu, "mode": res.mode, "source": res.source, "reason": res.reason,
                           "renderer": res.renderer, "kind": res.kind, "args": res.args, "env": res.env, "key": res.key}
    if res.channel:
        out["channel"] = res.channel
    if res.notes:
        out["notes"] = res.notes
    return out


def host_line(host: Optional[Host]) -> str:
    if host is None:
        return ""
    gpus = ", ".join(f"{g.vendor}:{g.device or '?'} ({g.driver})" for g in host.gpus) or "none found"
    where = "WSL2" if host.wsl else "container" if host.container else "native"
    return f"{host.os} {host.arch}, {where}; GPUs: {gpus}; driver: {host.driver_version or 'unknown'}"


def report_json(res: Result) -> Dict[str, Any]:
    """`probe --json`: the options plus everything that explains them."""
    out = options_json(res)
    out.update({"cache": res.cache_path, "browser": res.browser, "host": host_line(res.host),
                "tried": [vars(a) for a in res.attempts],
                "candidates": [{"name": c.name, "channel": c.channel, "args": c.args, "env": c.env, "want": c.want}
                               for c in res.candidates]})
    return out


def format_report(res: Result) -> str:
    verdict = "not decided (dry run)" if res.source == "dry-run" else "GPU" if res.gpu else "software"
    lines = [f"Rendering: {verdict} (mode {res.mode}, source {res.source})", f"Reason: {res.reason}"]
    if res.gpu:
        lines.append(f"Renderer: {res.renderer} [{res.vendor} {res.kind}]")
        lines.append(f"Launch options: channel {res.channel or 'default (headless shell)'}; args {' '.join(res.args) or '-'}; "
                     f"env {' '.join(f'{k}={v}' for k, v in sorted(res.env.items())) or '-'}")
    if res.host:
        lines.append("Host: " + host_line(res.host))
    if res.key:
        lines.append(f"Key: {res.key}" + (f" ({res.cache_path})" if res.cache_path else ""))
    if res.candidates:
        lines.append("Candidates, in order:")
        lines += [f"  {i}. {c.name}" + (" [discrete only]" if c.want == "discrete" else "") for i, c in enumerate(res.candidates, 1)]
    if res.attempts:
        lines.append("Tried:")
        for a in res.attempts:
            lines.append(f"  {a.name}: {a.decision}" + (f", {a.reason}" if a.reason else "") + (f" [{a.renderer}]" if a.renderer else "")
                         + (f" ({a.ms} ms)" if a.ms else ""))
    lines += [f"Note: {n}" for n in res.notes]
    return "\n".join(lines)


# --------------------------------------------------------------------------------------------------------------------
# Utilisation (one line for the skill's sampler loop)
# --------------------------------------------------------------------------------------------------------------------

def parse_nvidia_smi(text: Optional[str]) -> List[float]:
    """`--query-gpu=utilization.gpu --format=csv,noheader,nounits`: one integer per GPU, '[N/A]' when unsupported (F40)."""
    return [float(line.strip()) for line in (text or "").splitlines() if re.fullmatch(r"\s*\d{1,3}(?:\.\d+)?\s*", line)]


def parse_sysfs_busy(text: Optional[str]) -> List[float]:
    """amdgpu `gpu_busy_percent`: an integer percentage (F41)."""
    found = re.fullmatch(r"\s*(\d{1,3})\s*", text or "")
    return [float(found.group(1))] if found else []


def json_objects(text: str) -> List[Dict[str, Any]]:
    """Every top-level JSON object in a stream such as `intel_gpu_top -J`, which an interrupt leaves unterminated (F42)."""
    decoder, pos, found = json.JSONDecoder(), 0, []
    while True:
        start = text.find("{", pos)
        if start < 0:
            return found
        try:
            obj, end = decoder.raw_decode(text, start)
        except ValueError:
            return found
        if isinstance(obj, dict):
            found.append(obj)
        pos = end


def parse_intel_gpu_top(text: Optional[str]) -> List[float]:
    """The highest engine `busy` of the last complete sample; engine keys are `Render/3D/0` or `Render/3D`."""
    for sample in reversed(json_objects(text or "")):
        engines = sample.get("engines")
        if isinstance(engines, dict):
            busy = [float(v["busy"]) for v in engines.values() if isinstance(v, dict) and isinstance(v.get("busy"), (int, float))]
            if busy:
                return [max(busy)]
    return []


def parse_radeontop(text: Optional[str]) -> List[float]:
    """`radeontop -d - -l 1`: `<sec>.<usec>: bus 01, gpu 12.50%, ee 0.00%, ...` (F43)."""
    values = [float(m.group(1)) for m in re.finditer(r"\bgpu (\d{1,3}(?:\.\d+)?)%", text or "")]
    return values[-1:]


def parse_powermetrics(text: Optional[str]) -> List[float]:
    """`powermetrics --samplers gpu_power`: `GPU HW active residency:  12.34% (...)`, else 100 - `GPU idle residency` (F44, community)."""
    active = re.search(r"GPU HW active residency:\s*(\d{1,3}(?:\.\d+)?)%", text or "")
    if active:
        return [float(active.group(1))]
    idle = re.search(r"GPU idle residency:\s*(\d{1,3}(?:\.\d+)?)%", text or "")
    return [round(100.0 - float(idle.group(1)), 2)] if idle else []


def sample_util(system: System) -> List[Dict[str, Any]]:
    """Readings from every tool that is present: [{tool, percent}]. Missing, unprivileged, or failing tools add nothing."""
    readings: List[Dict[str, Any]] = []

    def add(tool: str, values: List[float]) -> None:
        readings.extend({"tool": tool, "percent": min(100.0, v)} for v in values)

    if system.which("nvidia-smi"):
        add("nvidia-smi", parse_nvidia_smi(system.run(["nvidia-smi", "--query-gpu=utilization.gpu",
                                                         "--format=csv,noheader,nounits"])))
    if system.os_name() == "linux":
        for entry in system.listdir("/sys/class/drm"):
            if re.fullmatch(r"card\d+", entry):
                add("amdgpu sysfs", parse_sysfs_busy(system.read(f"/sys/class/drm/{entry}/device/gpu_busy_percent", 16)))
        if system.which("intel_gpu_top"):
            add("intel_gpu_top", parse_intel_gpu_top(system.run(["intel_gpu_top", "-J", "-s", "500", "-n", "2"])))
        if system.which("radeontop") and not any(r["tool"] == "amdgpu sysfs" for r in readings):
            add("radeontop", parse_radeontop(system.run(["radeontop", "-d", "-", "-l", "1"])))
    if system.os_name() == "darwin" and system.which("powermetrics") and system.euid() == 0:
        add("powermetrics", parse_powermetrics(system.run(["powermetrics", "--samplers", "gpu_power", "-i", "500", "-n", "1"])))
    return readings


def util_line(readings: List[Dict[str, Any]]) -> str:
    if not readings:
        return "not measured"
    top = max(readings, key=lambda r: r["percent"])
    return f"gpu {top['percent']:.0f}% ({top['tool']})"


# --------------------------------------------------------------------------------------------------------------------
# Command line
# --------------------------------------------------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    # allow_abbrev=False everywhere: the guard matches `--playwright` literally (class change), and argparse would
    # otherwise accept `--play` or `--pl` for it and run the package at that path as a read.
    parser = argparse.ArgumentParser(prog="ccrew gpu", description="GPU for browser end-to-end runs, decided by a probe.",
                                     allow_abbrev=False)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (("probe", "probe (or reuse the cached probe) and report"),
                            ("options", "print the Playwright launch options (channel, args, env)")):
        p = sub.add_parser(name, help=help_text, allow_abbrev=False)
        p.add_argument("--mode", help=f"auto, on or off; default: the {ENV_MODE} variable, else auto")
        p.add_argument("--channel", help="the Playwright channel the tests use (default: the headless shell)")
        p.add_argument("--playwright", help="the playwright or playwright-core folder (default: resolved from the current folder)")
        p.add_argument("--json", action="store_true", help="machine-readable output")
        if name == "probe":
            p.add_argument("--force", action="store_true", help="ignore the cached result and probe again")
            p.add_argument("--dry-run", action="store_true", help="launch nothing; list the candidates in order")
    u = sub.add_parser("util", help="current GPU utilisation, one line", allow_abbrev=False)
    u.add_argument("--json", action="store_true")
    return parser


def main(argv: Optional[Sequence[str]] = None, system: Optional[System] = None, cwd: Optional[Path] = None,
         ctx_hooks: Optional[Dict[str, Any]] = None) -> int:
    args = build_parser().parse_args(list(sys.argv[1:] if argv is None else argv))
    system = system or System()
    if args.command == "util":
        readings = sample_util(system)
        print(json.dumps({"readings": readings, "line": util_line(readings)}) if args.json else util_line(readings))
        return 0
    try:
        mode = parse_mode(args.mode if args.mode is not None else system.env.get(ENV_MODE))
    except ValueError as exc:
        print(f"gpu: {exc}", file=sys.stderr)
        return EXIT_BAD_VALUE
    if args.channel and not CHANNEL_NAME.match(args.channel):
        print(f"gpu: --channel {clean(args.channel, 40)!r} is not a channel name (for example chromium, chrome, msedge)",
              file=sys.stderr)
        return EXIT_BAD_VALUE
    ctx = Context(system=system, cwd=(cwd or Path.cwd()).resolve(), channel=args.channel or None,
                  playwright=args.playwright or None,
                  **(ctx_hooks or {}))
    try:
        with sigterm_raises():
            res = resolve(ctx, mode, force=getattr(args, "force", False), dry_run=getattr(args, "dry_run", False))
    except KeyboardInterrupt:
        print("gpu: interrupted; the probe's browser was stopped", file=sys.stderr)
        return EXIT_INTERRUPTED
    for warning in res.warnings:
        print(f"gpu: warning: {warning}", file=sys.stderr)
    if args.command == "options":
        print(json.dumps(options_json(res)))  # always one JSON object: --json is accepted and changes nothing
    elif args.json:
        print(json.dumps(report_json(res), indent=2))
    else:
        print(format_report(res))
    if res.failed:
        print(f"gpu: {ENV_MODE}=on but the GPU cannot be used: {res.reason}", file=sys.stderr)
        return EXIT_NO_GPU
    return 0


if __name__ == "__main__":
    sys.exit(main())
