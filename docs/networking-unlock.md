# Networking Unlock — the lose-nothing path into the unit

**TL;DR:** The KW-NT3HDT firmware already carries a **complete Windows CE
networking subsystem in ROM** — full TCP/IP stack, USB host, and three live
servers (Telnet, FTP, HTTP). If we can get the unit onto a network, we log into
the **running radio** and do live software work — read/push files, read the
registry, change settings — **with nothing flashed and fully reversible**
(unplug the adapter and it's byte-for-byte as it was). This converts the project
from "blind-flash firmware and pray" into safe, live, additive work.

## Confirmed present in the firmware ROM (by module name)

Extracted from `analysis/extracted/navink-toc.txt` (111 modules + 121 files):

| Component | Modules found |
|-----------|---------------|
| TCP/IP stack | `tcpstk.dll`, `afd.dll`, `ndis.dll`, `winsock.dll`, `ws2.dll`, `ws2instl.dll`, `iphlpapi.dll`, `netbios.dll` |
| USB host | `usbhost.dll`, `USBDISK.DLL` (mass-storage class) |
| Service host | `services.exe` |
| **Telnet server** | `telnetd.dll` |
| **FTP server** | `ftpd.dll` |
| **Web server** | `httplite.dll` |

The hard parts — a working network stack and three servers — are **already in
the firmware**. We do not have to add, port, or build any of that.

## Known unknowns (honest gaps — not yet confirmed)

1. **Service autostart + ports.** Whether `services.exe` is configured to start
   `telnetd`/`ftpd`/`httplite` at boot, and on what ports / with what auth, lives
   in the **ROM registry section**, which is not yet parsed. The 121 ROM `FILES`
   entries came out with sizes but **no names** (name pointers unresolved), so the
   config can't be read from the current TOC. → RE task: parse the CE default
   registry out of the ROM, or (far easier) just read it live over Telnet once
   we're in (`HKLM\Comm\...`, `\Services\...`).
2. **No USB-Ethernet NIC driver by name in ROM.** `usbhost.dll` is the USB host
   controller stack; `ndis.dll` is the miniport framework — but there is **no
   `ax887*` / `asix*` / `rndis*` / `*ether*` NIC miniport** baked in. A USB-Ethernet
   adapter needs its own NDIS miniport driver, and on CE that driver is
   **CPU-specific (SH-4 here)**.

## What it takes to light it up

Two sub-steps, in order of leverage:

### Step 1 — give the unit a NIC it can talk to
A USB-Ethernet adapter + its SH-4 WinCE 5.0 NDIS miniport driver.

- **Canonical pick: ASIX AX88772.** It's the de-facto standard CE USB-Ethernet
  chip, and ASIX publishes WinCE 5.0 NDIS miniport driver **source**.
- **The catch:** a CE driver is per-CPU, so we need an **SH-4 build** of the
  miniport (`AX88772.dll`). Either find a prebuilt SH4 CE binary (unlikely
  off-the-shelf) or **compile ASIX's source with the SH-4 toolchain** → this is
  the toolchain-on-your-machine task (CeGCC Docker image / eVC4), the same
  foundation we need for all homebrew anyway.
- Driver gets dropped onto the nav SD (or `\Storage`) + one registry key to
  bind it. Fully reversible.

### Step 2 — make the servers answer
- If autostart is already on: adapter in → DHCP from your LAN → Telnet/FTP answer.
- If not: one registry entry under the services key to start `telnetd`/`ftpd`,
  which we can set live over whatever we get in through first (even USB mass
  storage via `USBDISK.DLL`, or the serial console at the bench).

## Why this is the strategic center of gravity

Once Telnet/FTP answer, **every other track gets easier and safer**:
- **Clock fix** → becomes "read the live registry / swap a file," testable on the
  running unit, instead of blind-patching a 3.6 MB blob and reflashing.
- **Boot splash** → push the animator + frames over FTP, no firmware flash.
- **Homebrew** (OBD gauges, media, retro) → copy an `.exe` over FTP and run it.
- **Everything stays additive and reversible** — the stock ROM is never written.

## Cloud-doable vs bench-doable

| Task | Where |
|------|-------|
| Parse ROM registry for autostart/ports | Cloud (RE) — optional, we can also just read it live later |
| Recover the 121 ROM filenames | Cloud (RE) |
| Build SH-4 `AX88772.dll` from ASIX source | **Your machine** (toolchain) |
| Buy/scavenge an AX88772 adapter (~$10) | You |
| Plug in, get a shell, read the live box | **Bench** |

## Risk / effort

- **Risk to the unit: essentially zero.** Nothing is flashed; a USB adapter and a
  dropped driver file are both unplug-to-undo.
- **Effort:** moderate — the gating item is the SH-4 driver build, which rides on
  standing up the toolchain (needed regardless).
