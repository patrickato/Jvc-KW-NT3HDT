# Firmware — JVC KW-NT3HDT v1.0.024.1300 (US)

The complete official JVC update package, unmodified, as distributed as `NT3_HDT.zip`.

- **Package super-version:** `S_V1_0_028_1300_forNT3HDT` (manifest `UpdateVersionControl.ini`
  references `S_V1_0_023_1300`).
- **Components:**
  - `MAIN_V1_0_024_1300/MainFw_1.0.024.1300.mfu` — main-controller firmware (packed). 570,524 B.
  - `NK_V1_0_024_1300/NaviNk_1.0.024.1300.nfu` — Windows CE 5.0 ROM image (cleartext). 50,332,160 B.
  - `HDR_VC0004.000/HDRFw_C0004.000.hfu` — HD Radio DSP firmware (cleartext). 1,065,087 B.
  - each folder has a `SumList.ini` (= `sum(bytes) mod 256`), plus top-level `UpdateVersionControl.ini`.
- **Integrity:** verify with `sha256sum -c SHA256SUMS.txt` from this folder.

## Version history (US KW-NT3HDT, per JVC change logs)

- **1.0.024.1300 — 10 May 2011** *(this package; the final/newest official release)*: fixes a
  reset when connecting a Motorola "DROID X"; optimizes Bluetooth ringtone volume.
- **1.0.009.1300 — 6 Aug 2010**: improves HD Radio weak-signal sound; improves Bluetooth (HFP) call
  quality and volume.

(Many in-service units, including the one this archive was built around, still run the older
1.0.009.1300.)

## Flashing procedure

> Power loss mid-update can brick the unit. Run the engine (or a stable 12 V supply); do **not**
> use a remote-start that could cut power, and do **not** detach the panel during the update.

1. Format an SD / SDHC card as **FAT32**, **128 MB or larger**, lock switch **off**.
2. Unzip the package; copy the extracted `S_V1_0_028_1300_forNT3HDT/` folder to the **root** of the card.
3. Insert the card into the **Monitor Panel** SD slot, then reattach the panel to the unit.
4. On boot an update prompt appears — press **[OK]**. The update takes **~10 minutes**.
5. When it finishes, remove the card and reattach the panel.
6. Confirm the version: **MENU → Navi Menu → Vehicle Info → System** (shows the software version).

## Caveat — the GPS clock (week-number rollover)

This firmware does **not** fix the GPS week-number rollover that makes the clock stick on a wrong
date (the SH-Navi GPS era lapsed around **23 Aug 2026**; the unit then boots to a default date and
rejects the GPS date). No official JVC fix exists — 1.0.024.1300 is the last release and its change
log says nothing about the clock. The real fix is to patch the nav code; see `analysis/` and
`research/`.

## Provenance

Package obtained from the official JVC/JVCKENWOOD distribution (mirrored on DriverGuide/Softpedia;
see `docs/LINKS.md`). Authenticity is self-verifying: it unzips to the exact tree above and the
`SumList.ini` byte-sums match. © JVCKENWOOD; archived here for preservation/repair.
