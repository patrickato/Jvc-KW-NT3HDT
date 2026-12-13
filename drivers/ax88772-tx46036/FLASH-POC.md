# Flashing the network PoC — complete procedure (with recovery first)

Goal: prove the chain end-to-end — our `Detect\400` registry hook fires on USB attach
and runs a client DLL loaded off the SD card — by watching for a marker file appear.
Everything here is reversible; nothing touches the bootloader.

## What you have (built by `analysis/scripts/package_sd.py`)
- **PoC card** (`poc_v200`): stock firmware with `NaviNk.nfu` patched to add
  `Detect\400 → \SD\ax88772.dll / DetectUSBEthernet`, plus `ax88772.dll` at the card root.
- **Recovery card** (`recovery_stock_v201`): *clean, unmodified* stock firmware, version
  bumped to 201 so it force-flashes over the PoC. **This is your undo — have it on a
  second card before you flash anything.**

Version numbers matter: the updater gates on the `NK_V1_0_xxx_1300` version, so each
successive flash must use a **higher** build number (his unit is 009 → PoC 200 →
recovery 201 → next PoC 202 …). Rebuild any card at any version:
`python3 analysis/scripts/package_sd.py /path/to/ax88772.dll`  (edit the build=NNN calls).

## Step 0 — build the real DLL and finish the PoC card
The PoC card currently has a **placeholder** `ax88772.dll`. Build the real one
(`ax88772_poc.c`) in eVC4 (see `TOOLCHAIN-SETUP.md`), then:
```
python3 analysis/scripts/package_sd.py  /path/to/your/ax88772.dll
```
That drops the real DLL into `cards/poc_v200/ax88772.dll`.

## Step 1 — make the recovery card first
1. Format an SD card **FAT32**.
2. Copy the entire contents of `cards/recovery_stock_v201/` to the card root
   (so the card root has the `S_V1_0_028_1300_forNT3HDT/` folder).
3. Label it "RECOVERY". Set it aside. This flashes clean stock over anything.

## Step 2 — make the PoC card
1. Format another SD card FAT32.
2. Copy the entire contents of `cards/poc_v200/` to the card root — that's the
   `S_V1_0_028_1300_forNT3HDT/` folder **and** `ax88772.dll` at the root.

## Step 3 — flash the PoC
1. Insert the PoC card into the **monitor-panel SD slot**, attach the panel.
2. Power on. The unit detects the card → **press OK/Yes to update**. ~5–10 min.
   **Do not cut power or detach the panel during the update.**
3. It reboots onto the patched firmware.

## Step 4 — run the test
1. **Leave the PoC card in the slot** (the card mounts as `\SD`, and that's where the
   driver lives — `\SD\ax88772.dll`). If the unit re-prompts to update on every boot,
   delete the `S_V1_0_028_1300_forNT3HDT` folder from the card (leave only
   `ax88772.dll`) and reinsert.
2. Plug **any USB device** (a plain flash drive is fine) into the front USB port.
3. Pull the SD card and check its root for **`ax_detect.txt`**.
   - **It appears, containing `ax88772 detect invoked …`** → the whole chain works:
     our registry hook fired, and our SD-loaded DLL ran. That's the win — on to the
     real NDIS driver.
   - **It doesn't appear** → the ASTLog/boot tells us where it broke; flash recovery and
     we diagnose (most likely the `\SD` path or the raw-hive load — both fixable).

## Step 5 — revert anytime
Flash the **RECOVERY** card (Steps 1/3). It force-flashes clean stock (build 201).
Afterward, remove it so it doesn't re-flash on the next boot.

## Honest unknowns (confirmed only by this flash — all recoverable)
- CE accepting `default.hv` stored **raw** at the relocated offset.
- The file-**MD5** convention (we used hvtool's; the unit's own seed hive fails
  `md5([0xfc:])`, so it's very likely unchecked).
- The one **JKCE header field** left untouched.
- The **`\SD`** mount path. If `ax_detect.txt` never appears but you want to rule the
  path out, the registry also has a "Storage Card" profile — repoint with
  `edit_hive(..., dll='\\Storage Card\\ax88772.dll')` and rebuild.
- Whether `\SD` is mounted at the instant the detect fires.
- That the updater force-flashes on a bumped version (the recovery card tests this too).
