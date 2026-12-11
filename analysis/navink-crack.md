# NaviNk — cracked

`NaviNk_1.0.024.1300.nfu` is the big component of the firmware package
(50,332,160 bytes = exactly 48.00 MiB). This documents its format end to
end and the extraction of its modules. **Result: fully opened. No crypto,
no signatures. The CPU and the whole OS are now known from the firmware
itself.**

## What it is

A **Windows CE 5.0 ("Windows Automotive") multi-region XIP ROM**, wrapped
in a thin JVC container tagged `JKCE`.

```
offset 0x00  00 00 1a a8 bc c1 a5 02 04 00 1a a8   (container header)
offset 0x0c  "NAVIGATION/JKCE/KW-NT3/MC13###"
offset 0x2a  84 47 00 00 ...                        (pad to 0x200)
offset 0x200 ECEC ...                               (CE ROM region 0 begins)
```

Five CE ROM regions (five `ECEC` signatures, at file offsets
`0x240, 0x42e70, 0x49004, 0x61a8a0, 0x11cfbc8`). Region 0 holds the kernel
+ all 111 OS/app modules.

## CPU — confirmed from the firmware (resolves the FCC redaction)

The FCC internal photos had the SoC markings blacked out. The firmware
answers it outright. Two driver modules name the part:

- `serial_scif_sh7723.dll`
- `GpioSh7723.Dll`

**SoC = Renesas SH7723** (SH-Mobile R family, **SH-4A core, little-endian**,
~400 MHz). The embedded PE machine type also reads **0x01A6 = SH4**. So every
tool is now pinned: disassemble as **SH-4A little-endian**.

## Address mapping (the key to reading it)

Region 0's `physfirst` = `0x881A0000`, and it maps to file offset `0x200`.
So for any virtual address `V` in region 0:

```
file_offset = V - 0x881A0000 + 0x200
```

The ROMHDR sits at file `0x2a5a84c` (virtual `0x8abfa84c`). It declares
`nummods=111`, `numfiles=121`, `usCPUType=0x01A6`. The module Table of
Contents follows it (`ROMHDR + 0x54`), 32 bytes per `TOCentry`:

```
+0x00 dwFileAttributes   +0x0c nFileSize     +0x10 lpszFileName(ptr)
+0x14 ulE32Offset(ptr)   +0x18 ulO32Offset   +0x1c ulLoadOffset
```

Verified: `nk.exe` has load address `0x881A0000`, i.e. file `0x200` — exactly
where region 0 starts. The formula is correct.

## Full contents

`extracted/navink-toc.txt` lists all **111 modules** and **121 files**. This
is the entire operating system of the radio. Highlights:

| Module | Size | Role |
|---|---|---|
| `nk.exe` | 334 KB | CE kernel |
| `coredll.dll` | 423 KB | CE core runtime |
| `NaviApp.exe` | 707 KB | **navigation engine** (GPS, clock, geocoder) |
| `Sysman.exe` | 616 KB | **system manager** (prime updater suspect) |
| `MSCApp.exe` | 49 KB | USB **mass-storage** app (update-media path) |
| `MscDev.Dll` | 24 KB | mass-storage device |
| `EntApp.exe` | 1.67 MB | entertainment / radio / media |
| `TtiApp.exe` | 71 KB | traffic (TMC/TTI) |
| `auirtdll.dll` / `auiapp.exe` | 537/22 KB | automotive UI runtime |
| `zlib.dll` | 31 KB | zlib (the 5 gzip streams in the image) |
| `NanDriveFormat/Fdisk.exe` | — | NAND flash tools |

## Module storage format, and why patching is trivial

Each module is stored as CE `e32_rom` + `o32_rom` section records (no MZ/PE
wrapper). Per section: `vsize, rva, psize, dataptr, flags`.

- **Code sections (`.text`) are stored RAW / uncompressed.** Confirmed on
  NaviApp (`.text` psize≈vsize, SH-4A opcodes at the section start).
- Only the **read/write data sections** (`.data`, `.pdata`) are CE-compressed
  (flagged with bit `0x2000`, psize ≪ vsize).

This matters enormously: **a code patch needs no decompression and no
repack.** Patch the bytes directly in `NaviNk.nfu` at the mapped file offset,
fix one checksum byte in `SumList.ini` (integrity = `sum(all bytes) mod 256`,
no signatures), and reflash via SD. The compressed data sections are never
touched.

## Extraction — reconstructed, Ghidra/Capstone-ready

`scripts/reconstruct.py` rebuilds any module into a valid SH-4 PE32 (copies
the raw code/rdata sections, leaves the CE-compressed data sections as
placeholders — not needed to disassemble the code). Three key modules are
in `extracted/`:

- `NaviApp.exe`, `Sysman.exe`, `MSCApp.exe`
- all validate: `machine=0x01A6 (SH4)`, subsystem 9 (WinCE GUI), 5 sections,
  `.text` + `.rdata` populated.

**Two independent disassembly paths, both confirmed working:**

1. **Ghidra** — load as language `SuperH4:LE:32:default:windows`, image base
   `0x10000`.
2. **In-session Capstone** (no GUI needed):
   ```python
   import capstone
   md = capstone.Cs(capstone.CS_ARCH_SH,
                    capstone.CS_MODE_SH4A | capstone.CS_MODE_LITTLE_ENDIAN)
   ```
   Produces clean SH-4A listings (verified on NaviApp's entry code).

## Leads for the two target routines

- **Clock / GPS-week rollover** → `NaviApp.exe`. It ingests GPS via
  `extDrvRegisterSDReceiveGpsData` / `extDrvUnregisterSDReceiveGpsData`
  (ASCII imports present in `.text`). The week→date conversion and the
  clock-set call live here; hunt the `.text` for the GPS epoch / week math
  (constants such as 604800, 1024, the 1980/1999 base) and the
  `SetLocalTime`/`SetSystemTime` call site.
- **`.mfu` decoder** (MainFw is the only packed blob) → most likely
  `Sysman.exe` (system manager/updater). Look for the LZSS-style loop
  (sliding window, flag-bit byte, window copy).

## Status

- [x] Container format fully mapped (JKCE + 5-region CE XIP)
- [x] CPU confirmed: Renesas **SH7723 / SH-4A LE** (from firmware, not FCC)
- [x] All 111 modules + 121 files enumerated (`extracted/navink-toc.txt`)
- [x] Integrity model confirmed: byte-sum mod 256, **no signatures**
- [x] NaviApp / Sysman / MSCApp reconstructed as SH-4 PEs
- [x] In-session SH-4A disassembly working (Capstone)
- [ ] Locate GPS-week→date routine (clock fix) in `NaviApp.text`
- [ ] Locate `.mfu` decoder in `Sysman.text`
- [ ] (optional) CE-decompress `.data` sections for full string xrefs
