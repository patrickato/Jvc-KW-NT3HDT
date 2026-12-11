# extracted/ — modules carved from NaviNk

Reconstructed Windows CE modules from `NaviNk_1.0.024.1300.nfu`, for
reverse engineering. See `../navink-crack.md` for the full container
format and method.

## Files

- `navink-toc.txt` — all 111 modules + 121 files in the CE ROM, with sizes.
- `NaviApp.exe` — navigation engine (GPS, clock, geocoder). Clock/rollover.
- `Sysman.exe` — system manager / updater. `.mfu` decoder suspect.
- `MSCApp.exe` — USB mass-storage app (update-media path).

## Provenance / caveats

These are **reconstructed** PE32 images, not byte-for-byte originals. The
raw code (`.text`) and read-only data (`.rdata`) sections are copied exactly
from the ROM; the two CE-compressed read/write data sections (`.data`,
`.pdata`) are left as zero-filled placeholders (not required to disassemble
the code). Regenerate any module from the firmware with:

```
python3 analysis/scripts/reconstruct.py \
  firmware/S_V1_0_028_1300_forNT3HDT/NK_V1_0_024_1300/NaviNk_1.0.024.1300.nfu
```

## Load for analysis

- **Ghidra:** language `SuperH4:LE:32:default:windows`, image base `0x10000`.
- **Capstone (headless):** `CS_ARCH_SH`, `CS_MODE_SH4A | CS_MODE_LITTLE_ENDIAN`.

CPU is Renesas **SH7723** (SH-4A core, little-endian).
