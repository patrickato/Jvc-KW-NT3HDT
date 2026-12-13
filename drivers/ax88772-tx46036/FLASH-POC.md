# Flash the Detect-chain PoC — complete procedure

Goal: prove the whole chain on real hardware before any hard driver work — that our
injected registry entry is honored, that the unit loads our DLL off the SD card, that
it runs, and that we can force-flash in and cleanly revert. Everything here is
reversible; nothing touches the bootloader.

## What the PoC does
`ax_poc.dll` is a tiny SH4 WinCE driver (hand-assembled, PE verified against the real
ASIX driver). It exports `DetectUSBEthernet(ctx)`. When the unit's `usbhost.dll` calls
it on USB attach, it creates the directory **`\SD\AX_DETECT_OK`** on the SD card and
returns 0 (declines the device, so it never disturbs normal handling). If that folder
appears, the entire mechanism works.

No compiler/VM needed — the DLL is prebuilt and validated:
machine SH4 (0x01a6), Subsystem WindowsCE, entry=DllMain, export `DetectUSBEthernet`,
import `COREDLL!CreateDirectoryW`, base-relocations present.

## The two cards (built by analysis/scripts/package_sd.py)
- **poc_v200/**  — stock firmware with `NaviNk.nfu` patched to add
  `Drivers\UHD\Detect\400 = {Dll:"\SD\ax88772.dll", Entry:"DetectUSBEthernet"}`,
  NK version bumped to 200 (force-flash), plus `ax88772.dll` (= our PoC) at the card root.
- **recovery_stock_v201/** — clean, unmodified stock firmware, NK bumped to 201 so it
  force-flashes *over* the PoC. This is your undo. Build it to a card FIRST.

Each successive flash needs a higher NK number (unit 009 → PoC 200 → recovery 201 →
next 202…). Rebuild any version with:
`python3 analysis/scripts/package_sd.py /path/to/ax_poc.dll`

## Step 1 — make the RECOVERY card first
1. Format an SD card **FAT32**.
2. Copy the entire contents of `recovery_stock_v201/` to the card root (so the root
   holds the `S_V1_0_028_1300_forNT3HDT/` folder). Label it "RECOVERY", set aside.

## Step 2 — make the POC card
1. Format a second SD card **FAT32**.
2. Copy the entire contents of `poc_v200/` to the card root — both the
   `S_V1_0_028_1300_forNT3HDT/` folder **and** `ax88772.dll` at the root.

## Step 3 — flash the PoC
1. Insert the POC card into the monitor-panel SD slot; attach the panel.
2. Power on → the unit detects the update → **press OK/Yes**. ~5–10 min.
   Do not cut power or detach the panel during the update.
3. It reboots onto the patched firmware.

## Step 4 — stop the re-flash loop, keep the DLL available
On the POC card, delete the `S_V1_0_028_1300_forNT3HDT` folder, leaving **only
`ax88772.dll`** at the root. Reinsert the card. (The card stays in: the driver loads
from `\SD\ax88772.dll`, and `\SD` is where the marker gets written.)

## Step 5 — run the test
1. Plug the **D-Link USB-ethernet adapter** into the unit's USB port. (Use the
   ethernet adapter specifically — the stock HID/disk/audio handlers ignore it, so our
   Detect\400 is the one that runs.)
2. Pull the SD card, check its root (on the HP):
   - **Folder `AX_DETECT_OK` present** → the full chain works. That's the green light
     for the real bridge driver.
   - **Not present** → the boot/ASTLog tells us where it broke; flash RECOVERY and we
     diagnose (most likely the `\SD` load path — see caveats).

## Step 6 — revert anytime
Flash the RECOVERY card (Steps 1 & 3). It force-flashes clean stock (NK 201). Afterward
remove it so it doesn't re-flash on the next boot.

## Honest unknowns — confirmed only by this flash, all recoverable
- Whether `usbhost.dll` loads the client via the full `\SD\ax88772.dll` path (vs a
  bare name searched only in `\Windows`). This is the main thing the PoC tests. If it
  fails here, the fix is a load-path change, not a redesign.
- Whether the updater force-flashes purely on the bumped NK version (the recovery card
  tests the same assumption).
- Whether `\SD` is mounted/writable at the instant Detect fires (it's where the DLL was
  loaded from, so it should be).
- The CE loader accepting our hand-built PE's relocations/imports (validated in
  software against the real ax88772b.dll; confirmed live only on load).
