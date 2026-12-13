# ax88772-tx46036 — USB-Ethernet driver for the KW-NT3HDT (custom OEM USB host)

A from-scratch CE 5.0 / SH-4 USB-Ethernet client targeting **this unit's TX46036
OEM USB host**, so the already-enabled **no-auth telnet + FTP** in ROM get a live
NIC. Target adapter: **D-Link DUB-E100 = USB `2001:1A02`** (AX88772), plus native
ASIX IDs `0B95:772A/772B/7720`.

Why a custom driver (not the stock ASIX `ax88772b.dll`): the stock driver registers
through Microsoft's `USBD`/`LoadClients`, which **this host does not use**. This host
uses a **detect-callback** model (`...\Detect\<N>\{Dll,Entry}` → `LoadLibrary` +
`GetProcAddress(Entry)` → call). Full RE writeup: `../../analysis/network-driver-re.md`.

## Status
- [x] Host USB model reverse-engineered (detect-callback; clients import coredll + AstLogApi only)
- [x] Detect ABI confirmed: `HANDLE Detect(void *ctx)` → handle (claimed) or 0
- [x] Claim pattern confirmed (open → control-IN 16B → close → match); templates: USBDISK/usbaudio/usbHid
- [x] NDIS confirmed live; in-ROM miniport template `Ne2000test.dll`
- [x] Debug path confirmed in-ROM: ASTLog (`AstLogMsg` + `AstLogSaveEnable` + `logsaver.dll`)
- [x] Front-end source skeleton + registry + bib (this dir)
- [ ] **Toolchain stood up on a dev box** (cannot be built in the analysis sandbox — see below)
- [ ] coredll transfer ordinals named + ctx struct offsets mapped (small; see RE doc §7a)
- [ ] AX88772 chip init ported from Linux `asix` / stock ASIX back-end
- [ ] First flash + ASTLog read; iterate

## Build environment (verified requirement)
This needs a **Windows CE 5.0 SH-4 (SH4 / little-endian) PE cross-toolchain**. Options:
1. **CeGCC `sh4-mingw32ce`** (open; Linux/Windows host). Build/obtain, then:
   `sh4-mingw32ce-gcc -O2 -shared -o ax88772.dll ax88772_detect.c ...`
2. **Microsoft eMbedded Visual C++ 4.0 + the CE 5.0 / Windows Automotive SH4 SDK**
   (what the OEM used — PDBs show `C:\WINCE500\...\SH4\retail`).

Verified on 2026-12-12: the cloud analysis sandbox has **no SH toolchain**, its
binutils has **no SH/SH4 target** (x86 only), and `gcc-sh4-linux-gnu` is not in apt —
so the binary is built on your dev box, not here. The source here is toolchain-ready.

## Install (on the unit, all reversible)
1. Build `ax88772.dll`.
2. Merge `ax88772.reg` into the ROM registry hive (adds the Detect entry + NDIS bind).
3. Add `ax88772.bib` module line; repack `NaviNk` with `analysis/scripts/repack.py`
   and fix the folder `SumList.ini` checksum (pipeline already verified).
4. Flash via SD. **Rollback = reflash the stock SD package** (one flash, byte-identical).

## Debug (no console needed — use the OEM's own logger)
The driver calls `AstLogMsg(...)` throughout. Enable persistence with
`AstLogSaveEnable` (via `logsaver.dll`) so the log is written to storage; pull it
after each boot. `seriallog.dll` is a serial backend if a port is ever reachable.

## Files
- `ax88772_detect.c` — detect/claim front-end + NDIS-miniport handoff skeleton (verified APIs; TODOs marked)
- `ax88772.reg` — registry: Detect registration + NDIS miniport/TCPIP bind
- `ax88772.bib` — ROM module entry
