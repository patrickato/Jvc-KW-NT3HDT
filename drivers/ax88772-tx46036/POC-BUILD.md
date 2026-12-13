# PoC build + flash — prove the approach before building the real driver

The smallest safe experiment: flash a DLL that just logs "I was called" when any USB
device is plugged in. If that line shows up in the ASTLog, the entire network plan is
validated (toolchain + our Detect hook + logging). If it doesn't, we learn exactly
where it breaks — all for near-zero risk.

## Toolchain (verified obtainable, Dec 2026) — eMbedded Visual C++ 4.0 SP4
CeGCC does **not** target SH4 (ARM/x86 only) — ignore that lead. The real, free path:
- **eMbedded Visual C++ 4.0** (free; the classic CE native IDE; targets SH3/**SH4**/ARM/MIPS/x86).
- **+ Service Pack 4** (adds Windows CE 5.0 targeting). Install SP4 on top of eVC4.
- **+ Windows CE 5.0 Standard SDK** (`STANDARD_SDK.msi`, still on microsoft.com,
  download id 17310) — the CE5 headers/libs (`windows.h`, `coredll`).
- eVC4 is 20-year-old software: it wants Windows 2000/XP. **Fastest path = a Win2000/XP
  VM** (VirtualBox). hpcfactor.com even hosts a pre-built eVC4-SP4 VM image.
- Note: eVC4 + Standard SDK builds apps/DLLs (enough for this PoC and the USB front-end).
  The **NDIS miniport** back-end later needs the DDK headers from **Platform Builder CE 5.0**
  — a separate, heavier install we'll tackle only after the PoC proves the approach.

## Build the PoC
1. eVC4 → new **WCE Dynamic-Link Library** project, empty, name `ax88772`.
2. Add `ax88772_poc.c`.
3. Active WCE configuration: **Win32 (WCE Standard SDK) SH4 — Release** (CPU = SH4).
4. Build → `ax88772.dll`. Sanity check it's SH4: a PE viewer should show machine
   `0x01A6` and subsystem `WINDOWS_CE_GUI` (same as the stock `ax88772b.dll` in the
   sibling folder).

## Flash + read the log
> The exact SD-update + registry-injection recipe is being pinned now (how this unit
> ingests an SD update, and how we add the `Detect\400` key into the ROM hive). It will
> land here as a copy-paste recipe. Shape:
1. Inject the `ax88772.reg` `Detect\400` key into the ROM registry hive + add
   `ax88772.dll` to the image (or side-load from the SD volume).
2. Repack `NaviNk` (`analysis/scripts/repack.py`), recompute `SumList.ini`, write SD.
3. **First: confirm your stock-restore SD re-flashes the unit** (the undo path).
4. Flash the PoC SD. Boot. Plug in any USB device.
5. Pull the saved ASTLog (`AstLogSaveEnable` persists it to storage). Look for
   `AX88772-PoC: DetectUSBEthernet invoked`.
6. If present → approach proven, proceed to the real driver. If absent → the log tells
   us whether the DLL loaded, whether Detect ran, etc. Revert anytime by reflashing stock.

## Success criterion
One line in the ASTLog: `AX88772-PoC: DetectUSBEthernet invoked, ctx=...`. That single
line de-risks the entire network build.
