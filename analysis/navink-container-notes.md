# NaviNk container notes (extraction target)

Quick structural probe of `NaviNk_1.0.024.1300.nfu` (50,332,160 B), to guide extraction.

- **Header (custom JKCE wrapper):**
  ```
  00 00 1A A8 BC C1 A5 02 04 00 1A A8  "NAVIGATION/JKCE/KW-NT3/MC13###"  84 47 00 00 ...
  ```
  Leading dwords look like sizes/offsets; the ASCII tag identifies the platform (`MC13`).
- **No `B000FF` record chain** — so this is **not** a plain Windows CE XIP ROM that `dumprom`
  reads directly. The JKCE wrapper (and likely a BINFS/IMGFS or custom layout underneath) must be
  parsed first.
- **`ECEC` markers** at offsets 576, 274032, 299012, 6400160, … and one `CECE` at 18680760 —
  consistent with CE ROMHDR-style structures living inside, but not a standard chain.
- **One plain PE** (DOS stub "This program cannot be run…") at offset **44,405,402** (~44.4 MB) —
  at least one module is stored uncompressed; most others are in CE ROM/compressed form (only one
  DOS stub across the whole 50 MB).
- Module names (`nk.exe`, `naviapp.exe`, `sysman.exe`, `mscapp.exe`, `cmd.exe`, `shell.exe`, …)
  and XML UI skins / `poi\*.png` refs are all readable as strings in the clear.

**Implication:** extraction is a two-step job — (1) parse the JKCE wrapper to find the CE image
region, (2) walk the CE ROM/BINFS to split modules. Best done by reading the loader logic in
`sysman.exe`/`mscapp.exe` under Ghidra (SH-4A LE) rather than guessing the format blind. See
`../research/mainfw-re-roadmap.md` §6.
