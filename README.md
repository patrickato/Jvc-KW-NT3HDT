# JVC KW-NT3HDT — firmware archive & reverse-engineering

A preservation archive and reverse-engineering workspace for the **JVC KW-NT3HDT** (and the
near-identical **KW-NT3HD** / EU **KW-NT3**): a 2011 double-DIN **Windows CE 5.0 "Windows
Automotive"** GPS / DVD / CD / USB / Bluetooth / HD-Radio head unit.

The unit is long discontinued. The goal here is to keep a **verifiable copy of the firmware** and
to **map out how to fully own the software**, so anyone still running one can repair, modify, or
rescue it — and so the firmware doesn't vanish when the last download mirror dies.

## Repo map

| Path | What |
|---|---|
| `firmware/` | The official JVC update package **v1.0.024.1300** (US), complete, with `SHA256SUMS.txt`. |
| `analysis/` | Original forensic analysis of the package + the scripts that produced it. |
| `research/` | A reverse-engineering roadmap for the one protected blob, `MainFw.mfu`. |
| `ideas/` | Brainstorm archive (AI-generated mod lists) + a fact-checked **consolidated roadmap**. |
| `docs/` | `LINKS.md` (everything-else index), `COLLECTING.md` (what's still to gather), `TOOLING.md` (how to equip). |

## State of the reverse-engineering (short version)

- **Integrity is trivial:** each component carries a `SumList.ini` = `sum(bytes) mod 256`. No
  cryptographic signatures anywhere. Repacking just means recomputing one byte.
- **`NaviNk.nfu` (50 MB) is cleartext** — a full Windows CE 5.0 ROM: the kernel (`nk.exe`),
  the nav app (`naviapp.exe`), and even `cmd.exe` / `shell.exe`. Fully readable, modifiable,
  reflashable. The GPS clock logic lives here.
- **`HDRFw.hfu` (HD Radio DSP) is cleartext.**
- **`MainFw.mfu` (570 KB) is the only protected blob** — but tests prove it is **not real
  encryption** (it has 16,639 repeated 16-byte blocks; AES and random data have zero). It's a
  **custom LZSS-style packer, possibly with a thin XOR/S-box** — weak and beatable.
- **CPU: Renesas SuperH SH-4A, little-endian** (Ghidra `SuperH4:LE:32:default:windows`).
- **The `MainFw` decoder sits in cleartext inside `NaviNk`**, so it can be recovered from the
  files in this repo alone — no hardware dump required.

Full detail: [`analysis/findings.md`](analysis/findings.md) and
[`research/mainfw-re-roadmap.md`](research/mainfw-re-roadmap.md).

## Hardware facts

- Models: **KW-NT3HDT** (US, HD Radio Traffic) · **KW-NT3HD** (US) · **KW-NT3** (EU). FCC ID **ASIV1A005**.
- OS: **Windows CE 5.0 "Windows Automotive"**, ~400 MHz **SuperH SH-4A**.
- Nav: Elektrobit **"Street Director"** on **NAVTEQ** maps (US) / **TeleAtlas** (EU).

## Verify the firmware

```
cd firmware
sha256sum -c SHA256SUMS.txt
```

## Copyright & status

The files under `firmware/` are **© JVCKENWOOD Corporation**, redistributed **unmodified** for
preservation and for interoperability / repair of discontinued hardware. All trademarks belong to
their owners. The original analysis, documentation, and scripts in this repo are provided under the
repository `LICENSE`; that license covers this repo's own content, **not** the JVC firmware.

This is right-to-repair / security-research work on **owned** hardware. The "reverse engineering
prohibited" line in the unit's manual is a third-party DRM (Rovi/DVD) licensing clause, separate
from the right to repair a device you own.

## Not (yet) mirrored here

Other models' firmware, the PDF manuals, FCC internal photos, and third-party tools are **linked**
in [`docs/LINKS.md`](docs/LINKS.md) rather than copied, because they couldn't be fetched from the
environment that built this repo. Drop any of them next to the firmware and they can be added.
