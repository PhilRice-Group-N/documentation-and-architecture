# Borrowed Legacy Raspberry Pi — Read-Only Audit

## Metadata

| Field | Value |
|---|---|
| **Audit ID** | `EDGE-M3-01` / `GV-EDGE-02` |
| **Last Updated** | 2026-12-11 |
| **Owner / Maintainer** | Shared Edge contact and Pi custody owner; assignment `[UNVERIFIED]` |
| **Source Repository** | `PhilRice-Group-N/edge-client` |
| **Related Blueprint Objectives** | `DO-1.1`, `DO-4.4`, `EDGE-OBJ-04` |
| **Document Status** | Draft — pending owner custody and on-device evidence |
| **Verified Against Commit SHA(s)** | `project-blueprint@6c5322970307e7b88d1fb1df65f99524f632caa7` (specification only; no Pi or edge-client commit audited) |

## Audit Status and Authorization (G-01)

- **Pi queried live:** No. No authorized SSH target or local Pi access was available in this workstation context.
- **Custody owner assignment:** `[UNVERIFIED]` — Issue #14 has no comments and its body states that custody assignment is pending.
- **Read-only access authorization:** `[UNVERIFIED]` — Issue #14 states access is blocked until the owner assigns custody and authorizes access.
- **On-device command results:** `[UNVERIFIED]` — no commands below have been run on the Pi; this record is a baseline and run sheet for the custody owner.
- **Safety boundary:** Do not energize or toggle any GPIO. Do not install, upgrade, or remove packages/runtime. Do not edit boot configuration. Do not fit or remove optical filters. The optional direct benchmark is out of scope for this audit.

## Hardware and OS Inventory

| Field | Observation |
|---|---|
| Board model (`/proc/device-tree/model`) | `[UNVERIFIED]` |
| CPU architecture (`uname -m`) | `[UNVERIFIED]` |
| Userspace bitness (`getconf LONG_BIT`) | `[UNVERIFIED]` |
| Kernel version (`uname -r`) | `[UNVERIFIED]` |
| RAM (`free -m`) | `[UNVERIFIED]` |
| OS release (`/etc/os-release`) | `[UNVERIFIED]` |

## Camera and Runtime Stack

| Field | Observation |
|---|---|
| Detected camera list | `[UNVERIFIED]` |
| `python3 --version` | `[UNVERIFIED]` |
| `picamera2` Python import availability | `[UNVERIFIED]` |
| `gpiod` Python import availability | `[UNVERIFIED]` |
| `gpioinfo` GPIO line metadata | `[UNVERIFIED]` |
| Chromium package/version | `[UNVERIFIED]` |
| GPU acceleration / compositor status | `[UNVERIFIED]` — collect `glxinfo -B` if already installed and inspect the existing display/compositor process list below; do not install tools or launch a kiosk/browser for this audit. Chromium-specific acceleration status stays `[UNVERIFIED]` unless already evidenced by an existing session. |

## Physical Inspection (De-Energized)

These checks require the Pi to be safely de-energized and a direct visual inspection by its custody owner. No physical inspection was possible for this audit.

- **GPIO 17 relay wiring, pinout, and continuity observation:** `[UNVERIFIED]`.
- **Safe de-energized relay state and actual LED mapping:** `[UNVERIFIED]`. The reported legacy convention (`dl` = IR, `dh` = White, `ip` = off) remains unverified on this unit.
- **IR-cut / optical filter presence and type:** `[UNVERIFIED]`.
- **REC-1:** Do not purchase or install a fixed 850 nm narrow bandpass filter on a single NoIR camera until the optical arrangement is resolved and signed off in the project decision register.

## Verbatim §8.2 Step 1 Command Log / Ready-to-Run Collector

The following Bash collector is prepared for the Pi custody owner. It is not a substitute for owner authorization. Run it directly on the Pi only after G-01 custody and read-only authorization are confirmed, then paste its complete stdout and stderr into this record. It runs diagnostic/listing commands only, skips absent tools, and never requests a GPIO value or changes a GPIO line direction. Python bytecode writing is disabled for import checks. It does not install or modify anything.

```bash
#!/usr/bin/env bash
# EDGE-M3-01: read-only legacy Pi inventory. No GPIO output or value reads.

set +e

run() {
  printf '\n$'
  printf ' %q' "$@"
  printf '\n'
  "$@" 2>&1
  rc=$?
  printf '[exit %s]\n' "$rc"
}

run cat /proc/device-tree/model
run uname -m
run getconf LONG_BIT
run free -m
run cat /etc/os-release

if command -v rpicam-hello >/dev/null 2>&1; then
  run rpicam-hello --list-cameras
elif command -v libcamera-hello >/dev/null 2>&1; then
  run libcamera-hello --list-cameras
elif command -v vcgencmd >/dev/null 2>&1; then
  run vcgencmd get_camera
else
  printf '\n[UNAVAILABLE] no supported camera-list command found\n'
fi

run uname -r
run python3 --version
if command -v python3 >/dev/null 2>&1; then
  printf '\n$ PYTHONDONTWRITEBYTECODE=1 python3 -c "import picamera2"\n'
  PYTHONDONTWRITEBYTECODE=1 python3 -c 'import picamera2' 2>&1
  rc=$?
  printf '[exit %s]\n' "$rc"
  printf '\n$ PYTHONDONTWRITEBYTECODE=1 python3 -c "import gpiod"\n'
  PYTHONDONTWRITEBYTECODE=1 python3 -c 'import gpiod' 2>&1
  rc=$?
  printf '[exit %s]\n' "$rc"
else
  printf '\n[UNAVAILABLE] python3 not found\n'
fi

if command -v gpioinfo >/dev/null 2>&1; then
  run gpioinfo
else
  printf '\n[UNAVAILABLE] gpioinfo not found; GPIO metadata [UNVERIFIED]\n'
fi

if command -v chromium-browser >/dev/null 2>&1; then
  run chromium-browser --version
elif command -v chromium >/dev/null 2>&1; then
  run chromium --version
else
  printf '\n[UNAVAILABLE] chromium-browser/chromium not found\n'
fi

if command -v glxinfo >/dev/null 2>&1; then
  run glxinfo -B
else
  printf '\n[UNAVAILABLE] glxinfo not found; GPU/compositor status [UNVERIFIED]\n'
fi

printf '\n$ printf display/session environment\n'
printf 'DISPLAY=%s\nWAYLAND_DISPLAY=%s\nXDG_SESSION_TYPE=%s\n' \
  "${DISPLAY-}" "${WAYLAND_DISPLAY-}" "${XDG_SESSION_TYPE-}"
printf '\n$ ps -eo pid,args | grep -E "[c]hromium|[w]eston|[w]ayfire|[l]abwc|[m]utter|[o]penbox|[x]fwm|[k]win_wayland"\n'
ps -eo pid,args | grep -E '[c]hromium|[w]eston|[w]ayfire|[l]abwc|[m]utter|[o]penbox|[x]fwm|[k]win_wayland' 2>&1
rc=$?
printf '[exit %s]\n' "$rc"
```

### Command output capture

| Command / observation | Raw output or result |
|---|---|
| `cat /proc/device-tree/model` | `[UNVERIFIED — not run]` |
| `uname -m` | `[UNVERIFIED — not run]` |
| `getconf LONG_BIT` | `[UNVERIFIED — not run]` |
| `free -m` | `[UNVERIFIED — not run]` |
| `cat /etc/os-release` | `[UNVERIFIED — not run]` |
| Camera list command (`rpicam-hello`, `libcamera-hello`, or legacy `vcgencmd`) | `[UNVERIFIED — not run]` |
| `uname -r` | `[UNVERIFIED — not run]` |
| `python3 --version` and imports | `[UNVERIFIED — not run]` |
| `gpioinfo` | `[UNVERIFIED — not run]`; no `gpioget` because the GPIO 17 electrical connection and line configuration have not been inspected. |
| Chromium version, `glxinfo -B`, and existing display/compositor process listing (when available) | `[UNVERIFIED — not run]` |

## Governing Specification and Decision

- [Edge guide §8.2, Step 1](https://github.com/PhilRice-Group-N/project-blueprint/blob/6c5322970307e7b88d1fb1df65f99524f632caa7/docs/edge/index.md#L292-L322) requires the read-only inventory before Gate 2. Its exact baseline commands are included above; additional checks collect the ABI, runtime, camera, GPIO metadata, and graphics details requested for this record.
- [ADR-6 — Legacy Raspberry Pi Deployment](https://github.com/PhilRice-Group-N/project-blueprint/blob/6c5322970307e7b88d1fb1df65f99524f632caa7/docs/adr/index.md#L67-L73) sets Hybrid Bridge (`hybrid_host_api`) as the Gate 2 default. Direct on-Pi inference requires a separate 5 warm-up + 30 measured run qualification and is not authorized by this audit.
- [DO-1.1, DO-4.4, and EDGE-OBJ-04](https://github.com/PhilRice-Group-N/project-blueprint/blob/6c5322970307e7b88d1fb1df65f99524f632caa7/docs/edge/index.md#L126-L144) require genuine hardware evidence and a read-only audit before capture/energizing claims.
- [Issue #14](https://github.com/PhilRice-Group-N/edge-client/issues/14) records pending custody assignment and authorization; its comments list was empty when checked on 2026-12-11.

## Remaining Items Before Gate 2 Sign-Off

- [ ] Pi custody owner and explicit read-only access authorization confirmed under G-01.
- [ ] Custody owner runs the collector and supplies verbatim output for each available on-device command.
- [ ] Board model, architecture, userspace/kernel bitness, RAM, OS, kernel, camera list, Python, `picamera2`, `gpiod`, Chromium, and graphics status replaced with observations; unavailable fields remain `[UNVERIFIED]`.
- [ ] De-energized visual inspection records GPIO 17 relay wiring/pinout/continuity and safe state without toggling any line.
- [ ] De-energized visual inspection records IR-cut / optical filter presence and type; REC-1 remains unresolved until formal sign-off.
- [ ] Human Project Owner accepts the audit record before any Gate 2 energizing or capture activity.
