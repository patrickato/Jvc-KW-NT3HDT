# NaviNk ROM — plaintext config extraction (2026-12-12)

The `.hv` registry hives are CE-compressed (need CEDecompress), but several
config `.ini` files are stored **raw** and reveal real tuning knobs + the
persistent-storage map. Extracted directly from the ROM.

## SysmanConfig.ini (system-manager config) — the good stuff
- `InstallBT=1` — Bluetooth present.
- **Button/display illumination palette** — 8 presets, RGB each, 5-bit (0–31):
  `IllumiColor1R/G/B` … `IllumiColor8R/G/B`. (e.g. color1 = 0,5,31 ≈ blue;
  color6 = 31,0,0 = red; color8 = 0,0,0 = off.) **Editable → custom illumination.**
- **Security / version-check flags:** `StartupCheckVersion=1`,
  `StartupUnitCheckVersion=0`, `UnitCheckVersion=0`, `DBSecurity=7`,
  `DBVoiceExtRestore=1`, `CheckUnitDBSecurity=0`, `UserImportSecurity=0`.
  (These gate DB/update security — relevant to the own-it / update path.)
- `StartDisplayDefaultNum=0`, `CarMakerDefaultNum=0` — default startup screen /
  car-maker skin index.
- **Persistent storage map** (comment: "for NT3 these are set in Sysman.cpp"):
  storage is an **mDoc (DiskOnChip / managed NAND)** + **FERAM**. LBAs:
  - `mDocSaveAreaStartLba=98320` (0x18010) — user save-file area start
  - `UpdateLba=118800` (0x1D010) — update-failure data
  - `SerialLba=118801` (0x1D011) — **unit Serial No.**
  - `SystemDataLba=118802` (0x1D012) — **SYSTEM data**
  - `AccumTimeLba=118803` (0x1D013) — **accumulated operating time**
  - `mDocSaveAreaSectors=20480` (0x5000)

## EntConfig.ini (entertainment/AV) — tunable AV behavior
- Volume caps/defaults: `AvVolumeMax=50`, `AvVolumeDefault=15`, `BtVolumeMax=50`,
  `TaVolumeMax=50`, `*VolumeLineMax=44`. **Raise the caps = louder ceiling.**
- Feature toggles: `SatEnable=1`, `BtEnable=1`, `OneSegEnable=0`,
  `DiscRearMonitor=0`, `SigTypeDefault=0`, `DispType=0`.
- Apple/iPod identity: `ModelNameForApple=Car Navigation`,
  `ModelNumberForApple=KW-NT3HDT`, `CompanyNameForApple=JVC`,
  `ManufacturerIDForApple=539827939`, `IPodDisplayImage=1`.

## SysInitSetting.ini / SaveFilesList.ini / UserDataList.ini
- Map of every runtime settings file, its max size, and **where it persists**:
  `F` = FERAM, `M` = mDoc. Covers Ent* (AV/BT/tuner), LS*/POI/Destination (nav),
  Sysman* (system), Learning.dat.
- Shows exactly what each init level wipes: `[USER]` / `[NAVI]` / `[FACTORY]`
  (factory reset clears the most, incl. SerialLba-adjacent system files).

## What this unlocks
- **Live-editable knobs** once we're in: illumination colors, AV volume ceilings,
  rear-cam/1Seg/sat toggles — all in `.ini` files on writable FERAM/mDoc.
- A **storage map** (mDoc LBAs for Serial / SystemData / AccumTime) for the
  own-it / backup / restore work.

## Still compressed (need CEDecompress)
`default.hv` (38846→159744), `boot.hv`, `user.hv` (the registry — telnet/FTP
autostart, USB bindings, time/GPS keys), plus `initdb.ini`, `ceconfig.h`.
Note: the registry's one most-wanted answer (telnet/FTP autostart) is also
trivially read **live** once we have a shell — so the hive decompress is a
breadth play, not critical-path.
