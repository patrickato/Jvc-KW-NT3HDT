# Forensic analysis of the KW-NT3HDT firmware package (v1.0.024.1300)

Original analysis of the official update package. Every number here is reproducible from the
files in `firmware/` using the scripts in `analysis/scripts/`.

## Package layout & integrity

```
S_V1_0_028_1300_forNT3HDT/
├── UpdateVersionControl.ini          92 B   (manifest: lists the 3 component folders)
├── HDR_VC0004.000/
│   ├── HDRFw_C0004.000.hfu            1,065,087 B   HD Radio DSP firmware
│   └── SumList.ini                    56 B
├── MAIN_V1_0_024_1300/
│   ├── MainFw_1.0.024.1300.mfu          570,524 B   main-controller firmware (PACKED)
│   └── SumList.ini                    62 B
└── NK_V1_0_024_1300/
    ├── NaviNk_1.0.024.1300.nfu       50,332,160 B   Windows CE 5.0 ROM (CLEARTEXT)
    └── SumList.ini                    64 B
```

**Integrity = `sum of all file bytes, mod 256` (decimal), one line per `SumList.ini`.** No
cryptographic signatures or certificates anywhere in the package. Confirmed by matching the
manifest value to a recomputed byte-sum for all three blobs:

| Blob | manifest value | recomputed `sum(bytes) % 256` |
|---|---|---|
| MainFw_1.0.024.1300.mfu | 90 | 90 ✓ |
| NaviNk_1.0.024.1300.nfu | 245 | 245 ✓ |
| HDRFw_C0004.000.hfu | 120 | 120 ✓ |

Implication: **repacking is trivial** — modify a blob, recompute one byte, rewrite its
`SumList.ini` (and bump versions in `SumList.ini`/`UpdateVersionControl.ini`). No signing to defeat.

## The three blobs, compared

| Blob | Size | Entropy (bits/byte) | Repeated 16-B blocks | Verdict |
|---|---|---|---|---|
| MainFw .mfu | 570,524 | **8.000** (uniform) | **16,639** | packed/obfuscated (weak, not crypto) |
| NaviNk .nfu | 50,332,160 | 6.059 | 4,631 | **cleartext** WinCE 5.0 ROM |
| HDRFw .hfu | 1,065,087 | 6.641 | — | cleartext DSP image (0xC9 fill padding) |

## MainFw forensics — it is NOT real encryption

Measured on `MainFw_1.0.024.1300.mfu`:

- **Entropy 8.000 bits/byte**, byte histogram near-perfectly uniform (per-value count min 2094 /
  mean 2228 / max 2339). So the payload is scrambled/compressed, not plaintext.
- **16,639 of 35,657 aligned 16-byte blocks are repeats (~47%).** Controls on same-size data:

  | Input | repeated 16-byte blocks |
  |---|---|
  | `os.urandom` | **0** |
  | AES-128-ECB (random plaintext) | **0** |
  | AES-128-CTR (random plaintext) | **0** |
  | NaviNk (cleartext) | 4,631 |
  | **MainFw** | **16,639** |

  A real cipher (AES/CBC/CTR/stream) destroys all multi-byte repeats → it cannot produce this.
- **Repeats are phase-independent:** counting 16-byte-block repeats starting at byte offset 0..15
  gives ~16,600–16,800 at *every* phase. So the repetition is **not aligned to a 16- or 8-byte
  cipher block** → rules out ECB.
- **No periodicity:** byte-shift self-match fraction d[i]==d[i+s] is flat at ~1/256 for shifts
  1..48 → not a short repeating-key XOR (a modal-block XOR "break" attempt left entropy at 8.000).
- **A 27-byte motif recurs ~89 times** at irregular, scattered offsets concentrated in a band
  starting near byte 217,000. Between two occurrences the match extends to 27 bytes.
- **Size mod 16 = 12** → a likely ~12-byte header/trailer (length or CRC) around the payload.

**Conclusion:** `MainFw.mfu` is a **custom byte-oriented compressor (LZSS/LZ77-family), possibly
with a thin one-byte XOR or static S-box on top** — a "compression that superficially looks
encrypted." Phase-independent multi-byte repeats with no periodicity are the signature of
byte-aligned LZ tokens over source data with large constant/repeated regions. See
`research/mainfw-re-roadmap.md` for the cross-referenced argument.

## NaviNk — a full Windows CE OS, in the clear

Internal header string: `NAVIGATION/JKCE/KW-NT3/MC13###`. The module table reads plainly and
includes an entire CE OS plus the nav app and a shell:

- **OS:** `nk.exe` (CE kernel), `coredll.dll`, `filesys.exe`, `gwes.exe`, `services.exe`,
  `device.exe`, **`shell.exe`**, **`cmd.exe`**, `cemgrc.exe`.
- **Apps:** `naviapp.exe`, `auiapp.exe`, `entapp.exe`, `mscapp.exe`, `ttiapp.exe`, `sysman.exe`.
- **Resources:** ~1,944 PNGs, XML UI skins/layouts, a TTF font, 40 `.dat` files (POI, favorites,
  tuner station list, DR "learning" data), NAND partition tools (`nandrivefdisk`/`nandriveformat`).
- **Date/time OS calls present in cleartext:** `GetDateFormatW`, `SetDaylightTime`,
  `EnumDateFormatsW`, `UpdateNLSInfo`. Crypto imports present: `MD5Update`, `A_SHAUpdate`.

Because the nav sets the clock from GPS, the **GPS-date / rollover logic is in `naviapp.exe`**,
which is in the clear and directly patchable. And because the on-device updater that applies
`MainFw.mfu` lives in this same cleartext CE image, **the `.mfu` decoder is sitting here in
cleartext** — so MainFw can be cracked from files alone, without a hardware dump.

## Ownership map (what can be modified today)

| Component | State | Can we read/modify/reflash now? |
|---|---|---|
| NaviNk CE OS + nav app + all resources | cleartext | **Yes** — including running own code via `cmd`/`shell` |
| HDRFw (HD Radio DSP) | cleartext | Yes (niche) |
| SumList.ini / UpdateVersionControl.ini | plaintext | Yes (integrity is sum-mod-256) |
| MainFw (main-controller app) | packed | Not yet — need the decoder (which is in NaviNk) |

## Hardware / disassembler target

- CPU: **Renesas SuperH SH-4A, 32-bit, little-endian**, ~400 MHz. Ghidra language
  `SuperH4:LE:32:default:windows` (PE machine `0x1A6`). *Not* ARM, *not* x86.
- Model/FCC: KW-NT3HDT (US) / KW-NT3HD (US) / KW-NT3 (EU). FCC ID **ASIV1A005**.

## Reproduce

From the repo root (scripts default to `firmware/S_V1_0_028_1300_forNT3HDT/...`):

```
python3 analysis/scripts/checksum_sumlist.py        # confirm sum-mod-256 integrity
python3 analysis/scripts/entropy_and_headers.py     # entropy + header/footer + string density
python3 analysis/scripts/control_vs_aes_random.py   # repeated-block control test (needs numpy, pycryptodome)
python3 analysis/scripts/blocksize_phase_scan.py    # phase-independence of the repeats
python3 analysis/scripts/repeat_offset_map.py       # the 27-byte motif + offsets
```
