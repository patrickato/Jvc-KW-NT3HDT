# Networking Unlock — the lose-nothing path into the unit

**TL;DR:** The KW-NT3HDT firmware already carries a **complete Windows CE
networking subsystem in ROM** — full TCP/IP stack, USB host, and three live
servers (Telnet, FTP, HTTP). And the one piece that *isn't* in ROM — a
USB-Ethernet NIC driver — **already exists as a prebuilt SH-4 CE 5.0 binary from
ASIX** (no compile needed). So the plan is: plug in a specific USB-Ethernet
adapter, drop in ASIX's driver, and log into the **running radio** over FTP/Telnet
— read/push files, read the registry, change settings — **with nothing flashed
and fully reversible.** This turns the project from "blind-flash and pray" into
safe, live, additive work.

## Confirmed present in the firmware ROM (by module name)

From `analysis/extracted/navink-toc.txt` (111 modules + 121 files):

| Component | Modules found |
|-----------|---------------|
| TCP/IP stack | `tcpstk.dll`, `afd.dll`, `ndis.dll`, `winsock.dll`, `ws2.dll`, `ws2instl.dll`, `iphlpapi.dll`, `netbios.dll` |
| USB host | `usbhost.dll`, `USBDISK.DLL` (mass-storage class) |
| Service host | `services.exe` |
| **Telnet server** | `telnetd.dll` |
| **FTP server** | `ftpd.dll` |
| **Web server** | `httplite.dll` |

The hard parts — a working stack and three servers — are **already in the
firmware**. We don't have to add, port, or build any of that.

## The NIC driver — SOLVED (prebuilt SH-4 binary exists)

ASIX publishes a **prebuilt Windows CE 5.0 NDIS driver for the AX88772 on the
Renesas SH-4 platform** (the "US7750R HARP/Aspen SH4" build, driver
v1.0.15.0, 2015-03-16, ~954 KB). This is the exact class of CPU our unit runs
(SH-4 / SH7723), so **no toolchain and no compile is needed just to get on the
network.** (The toolchain is still worth standing up later for homebrew — but
it's off the networking critical path now.)

**Driver package contents** (per ASIX's WinCE 5.0 install guide):
- `AX88772.DLL` — the NDIS miniport driver
- `EHCI.DLL` — updated USB-2.0 host-controller driver (fixes a documented USB
  hot-swap bug; use if the stock EHCI misbehaves)
- `PROJECT.REG` — the registry entries that bind the driver
- `PROJECT.BIB` — only needed if building into a ROM image; not needed for drop-in
- `RELEASE.PDF` — notes

Install is **a `.dll` + a registry merge** — not a ROM flash.

Source: ASIX AX88772 driver download page, `asix.com.tw` (Drivers → AX88772 →
"Windows CE 5.0 / Mobile 5 / Mobile 6 Driver … For Renesas US7750R HARP(Aspen)
SH4 platform"). **TODO: archive the SH-4 driver zip into this repo** for
preservation (ASIX has pulled old drivers before).

## The adapter — exactly what to get (and what to avoid)

The driver binds to the **ASIX AX88772 / AX88772A**, USB ID **`0b95:7720`**.
Any plain USB **2.0** (not 3.0) ASIX **Fast-Ethernet (100 Mbit)** dongle is the
target. These are everywhere in e-waste.

| Get (AX88772 / 772A — `0b95:7720`) | Avoid |
|---|---|
| Linksys USB300M **v1** | **AX88179** (`0b95:1790`) — USB-3 Gigabit, different driver |
| Airlink101 ASOHOUSB | Any **Realtek** RTL8152 / RTL8153 dongle — no SH-4 CE driver |
| Belkin F4U047 rev B00 | Gigabit / USB-3.0 adapters in general |
| CablesToGo 39998 | |
| Nyko Net Connect for Wii | |
| Most generic 2008–2014 "USB 2.0 → RJ45" dongles | |

**The one check that matters:** on any Linux box, `lsusb` must show
`0b95:7720`. `0b95:1790` is the wrong (Gigabit) chip. A Realtek ID is wrong.

## Known unknown (one honest gate remains)

**Getting the first files onto the unit is a chicken-and-egg:** we need a NIC to
FTP in, but installing the NIC driver means putting `AX88772.dll` + the registry
keys onto the unit first. Resolving that needs one of:

1. **Bench / UART serial console** (cleanest) — a shell to copy the driver and
   set the registry. This is the same bench session as the recovery-net work, so
   the two converge. **First foothold → permanent network access afterward.**
2. **Driver-in-ROM + flash** — fold the driver into a rebuilt NaviNk image and
   flash it. Legitimate *once we have the UART recovery net*, since we hold the
   pristine stock to restore. Uses the existing repack/checksum safety net.
3. **USB mass-storage / SD path** — `USBDISK.DLL` is present and nav data lives
   on SD; *if* the unit can load a driver or registry fragment from removable
   media, that's a no-open-case route. Unconfirmed — worth probing at the bench.

**Update (ROM registry dig):** the servers are stock CE. `telnetd.dll` reads
`HKLM\COMM\TELNETD` (`IsEnabled`, `UseAuthentication`, `UserList`) and **spawns
`CMD.EXE` on connect**; `ftpd.dll` reads `HKLM\COMM\FTPD` (`IsEnabled`,
`AllowAnonymous`, `AllowAnonymousUpload`, `VROOTS`). Both `CMD.EXE` (60 KB) and
`SHELL.EXE` (64 KB) are in ROM — so **a telnet login lands at a real interactive
command shell**, not just file transfer. One stock-CE gotcha in our favor: if
`UseAuthentication` isn't set, telnetd allows all users with **no password**.

The only value still unknown — whether `IsEnabled` defaults to 1 — lives in the
ROM's **compressed** default registry (not plaintext, so not string-readable from
here). It's **not on the critical path**: the same bench foothold that installs
the NIC driver can read and flip these keys live (`reg` from `CMD.EXE`) in one
shot. Decompressing the ROM hive just to learn a boot default we'll set anyway
isn't worth it.

## Will the SH-4 driver load on *our* SH-4?

High odds, not yet proven. The AX88772 miniport is board-agnostic CE code (the
adapter sits on the USB bus, abstracted by `usbhost`/EHCI), and SH7723 is
SH-4-ISA compatible with the reference SH-4 build. Real risks: (a) EHCI/USB-host
behavior differences, (b) whether the unit's USB port runs host mode for a
non-mass-storage device. Both are bench-testable, both are unplug-to-undo.

## Why this is the strategic center of gravity

Once Telnet/FTP answer, **every other track gets easier and safer**:
- **Clock fix** → read the live registry / swap a file, testable on the running
  unit, instead of blind-patching a 3.6 MB blob.
- **Boot splash** → push the animator + frames over FTP, no flash.
- **Homebrew** (OBD gauges, media, retro) → copy an `.exe` over FTP and run it.
- **Everything stays additive and reversible** — stock ROM is never written.

## Cloud-doable vs bench-doable

| Task | Where |
|------|-------|
| Archive the ASIX SH-4 driver zip into the repo | Cloud (if a reachable mirror exists) / you |
| Parse ROM registry for autostart/ports; recover 121 filenames | Cloud (RE) — optional, can read live later |
| Scavenge/buy an AX88772 (`0b95:7720`) adapter | You — e-waste friendly |
| First foothold: UART serial console | **Bench** |
| Drop driver + reg (or flash driver-in-ROM w/ recovery net) | **Bench**, then live forever after |

## Risk / effort

- **Risk to the unit: essentially zero.** Nothing is flashed on the live-access
  path; a USB adapter + a dropped driver file are both unplug-to-undo. The
  flash path is gated on the UART recovery net + the pristine-stock safety net.
- **Effort:** the compile barrier is gone. The gating item is now just the
  one-time bench foothold (UART), which we wanted for recovery anyway.
