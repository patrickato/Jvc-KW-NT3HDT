# Analysis scripts

Short, dependency-light Python used to produce `../findings.md`. Paths default to the firmware in
`firmware/S_V1_0_028_1300_forNT3HDT/...`; run from the **repo root**. Some need `numpy` (and
`pycryptodome` for the AES control).

| Script | What it does | Key result |
|---|---|---|
| `checksum_sumlist.py` | Tries 8-bit checksum candidates (sum&0xFF, 2's-complement, XOR, CRC-8 variants) against the `SumList.ini` values | All three match **`sum(bytes) % 256`** |
| `entropy_and_headers.py` | Shannon entropy, byte-printable %, head/tail bytes, 16-segment entropy | MainFw = flat **8.000** (packed); NaviNk header is cleartext `NAVIGATION/JKCE/KW-NT3/MC13` |
| `ecb_and_uniformity.py` | Byte-uniformity, aligned 16-/8-byte repeated-block counts, header-vs-rest entropy | MainFw: uniform bytes + many repeats |
| `control_vs_aes_random.py` | Repeated-16-byte-block count on MainFw vs `os.urandom` vs AES-ECB/CTR vs NaviNk | MainFw **16,639** vs random/AES **0** → not a real cipher |
| `blocksize_phase_scan.py` | Repeat counts by start phase (0..15 / 0..7) + size-mod-16 | Repeats are **phase-independent** → not block-cipher-aligned |
| `repeat_blocks_and_xor_break.py` | Top repeated blocks, shift autocorrelation, attempt a repeating-XOR break with the modal block | No periodicity; XOR break fails (entropy stays 8.0) |
| `repeat_offset_map.py` | Finds all offsets of the most common block, gap histogram, run length | A **27-byte** motif recurs ~89× at irregular offsets near byte 217,000 |

> These are investigation scripts kept for reproducibility, not polished tooling. The decisive
> next step (recovering the `.mfu` decoder from `NaviNk.nfu` in Ghidra as SuperH SH-4A LE) is
> described in `../../research/mainfw-re-roadmap.md`.
