# Consolidated roadmap — fact-checked & prioritized

Merges both brainstorm lists, dedupes them, drops the wrong assumptions, and orders them against
what we've actually confirmed. See `analysis/findings.md` and `research/mainfw-re-roadmap.md`.

## Ground truth we're building on

- **OS:** Windows CE 5.0 "Automotive". **CPU: Renesas SuperH SH-4A, little-endian** (Ghidra `SuperH4:LE:32:default:windows`).
- **Integrity:** `sum(bytes) mod 256` per component. No signatures. **Repack is open.**
- **`NaviNk.nfu` (50 MB): cleartext** custom JKCE container wrapping a CE image — kernel, `naviapp.exe`, and `cmd.exe`/`shell.exe`. The clock/GPS logic and the on-device `.mfu` updater both live here.
- **`MainFw.mfu` (570 KB): packed** (custom LZSS-ish, not crypto) — the one locked blob; its decoder sits in cleartext inside `NaviNk`.
- **`HDRFw.hfu`: cleartext** HD Radio DSP image.

## The critical path (do these in order)

1. **Baseline + safety.** Keep the stock package untouched (this repo). Build a FAT32 SD "cartridge" set: stock-recovery / daily / experimental. Bench on a 12 V 10 A supply with the faceplate off (SD slot is in the panel). *(A-1, A-2, B-7..B-13)*
2. **Crack the `NaviNk` container** → extract `naviapp.exe`, `sysman.exe`, `mscapp.exe`, etc. (JKCE wrapper first, then the CE image). *(B-8, B-9, B-16)*
3. **Ghidra, SH-4A LE** → find the `.mfu` decode routine (xref `MainFw`/`.mfu`/`SumList`) and the GPS-date handling (xref the date APIs). Transcribe the decoder to Python. *(research step 1)*
4. **Fix the clock** by patching the rollover handling in `naviapp.exe` (unencrypted), recompute `sum%256`, reflash via SD. *This is the first real, useful win.*
5. **Own `MainFw`** using the decoder from step 3; decode → patch → re-encode → fix `sum%256` → flash. Now you own 100%.
6. **Then** the cosmetic/feature mods become trivial.

## Phase 1 — Software only, no hardware (the available wins)

- Boot splash / startup logo / UI skins / menu art. *(A-3,A-5,B-2,B-3,B-24,B-82)*
- Custom startup/shutdown chime; kill button beeps & nag screens. *(A-4,A-8,B-24,B-25,B-81)*
- Registry edits: default volume, brightness curve, auto-dim, 24h/region/metric. *(A-9,B-6,B-15)*
- Parking-brake / speed-lockout bypass in the app layer (not just the wire). *(A-10,B-38)*
- Unlock NT3HD↔NT3HDT feature deltas (same board); drop dead Total Traffic services. *(A-11,B-40,B-41)*
- Load custom POI sets and nav voices. *(A-6,A-7,B-29)*
- **The clock fix** (critical path step 4).
- Get your own code to run (`cmd.exe`/`shell.exe` are in the image → launcher/MortScript/ceFFM shell, or chain-load your own EXE). *(B-19..B-23)*
- Repack a one-insert image that restores your UI; a hidden "panic"/recovery image. *(B-35,B-44)*
- Fun: fake BSOD-then-repair, demo attract loop, stats page, countdown. *(B-42,B-43,B-99)*

## Phase 2 — Hardware

- **Find the debug UART** (3.3 V TTL, SCIF; try 115200 8N1). Boot log → eboot banner. *(A-36,B-46)* — your Flipper or a USB-TTL adapter does this.
- **Dump the NAND** via the eboot console (easiest), ISP, or chip-off — full recovery image + the Main-MCU firmware post-decode (ground truth for the decoder). *(A-36,B-47)*
- Read the exact SoC part from the board / FCC photos (settles 333 vs 400 MHz die).
- Tap the internal **GPS UART** for clean NMEA; sniff the HD Radio **Silicon Labs** tuner I2C/SPI. *(A-29,A-30,B-30)*
- CAN/steering-wheel-control sniff for button mapping. *(A-37,B-56,B-58)*
- Bench harness: 12 V supply, speaker loads, switch panel. *(B-48)*

## Phase 3 — Repurpose / creative (sidestep WinCE)

- **Pi (or Android stick) on the AV input** = dumb-display CarPC; touch-panel resistive→USB-HID bridge (Pico/Arduino + ADC). *(A-27,A-28,B-50,B-51,B-62)* — the strongest "just make it good" path.
- Gut-and-keep-the-shell: Pi 5 inside, stock looks. *(B-67)*
- Boombox / suitcase-nav / bench-display / photo-frame / home-assistant panel repurposes. *(A-38,B-68,B-69,B-70,B-83,B-89)*
- Emulators, media players, dashcam, rear-seat screen. *(A-31,A-32,B-66,B-71,B-72)*

## Lowest-effort, highest-learning first picks

Clock fix (step 4) is the motivating win. UART (Phase 2 first item) unlocks everything after it.
Pi-on-AV (Phase 3 first item) is the best outcome if WinCE fights back.
