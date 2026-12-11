# Ideas — brainstorm archive (read this first)

`mod-ideas-list-A.md` and `mod-ideas-list-B.md` are **AI-generated brainstorm lists** collected by
the owner (sources include Venice AI). They're kept for inspiration — they are **not verified**,
and several of their technical claims are already contradicted by this repo's hands-on analysis.
For the fact-checked, prioritized plan, see **[`consolidated-roadmap.md`](consolidated-roadmap.md)**.

## Reality-check (brainstorm claim vs. what we actually confirmed)

| Claim in the lists | Reality (from `analysis/findings.md` + `research/`) |
|---|---|
| "ARM SoC" / "write a CE ARM binary" (list B) | **Wrong — it's Renesas SuperH SH-4A, little-endian.** Toolchain/disassembler target is SH-4A (Ghidra `SuperH4:LE:32:default:windows`), not ARM. |
| "verify whether the updater checks signatures" / "no signing chain in your way" | **Resolved: no signatures at all.** Integrity is a single byte: `sum(bytes) mod 256` per `SumList.ini`. Repack is wide open. |
| "loose files, CABs, DLLs, EXEs" in the zip | **Partly.** The package is 3 blobs. `NaviNk.nfu` is a custom **JKCE container** wrapping a Windows CE image (not loose CABs); `MainFw.mfu` is packed; `HDRFw.hfu` is the HD Radio DSP image. |
| "iGO Primo swap — well-trodden territory" | **Optimistic.** The community *dead-ended* on these JVC "NT" units — no public custom shell or nav swap. Doable, but it's original work, gated on getting code to run (the SD autorun was deliberately disabled in the registry hives). |
| "drop a launcher / reg tool on SD and it runs" | Needs the autorun/hive path opened first — not a given on this model. |
| "pull a full NAND dump before you modify anything" | Good advice, but **not required for the software wins** (the clock fix and most mods live in the cleartext `NaviNk`). NAND access matters for recovery and for cracking the encrypted `MainFw`. |
| "boot Linux from SD" / "QEMU the unit" | Possible in theory; gated entirely on SoC bring-up for an obscure SH-4A nav part. Low priority / high effort. |

## What the lists get right

- The unit is genuinely open on the nav side; the SD update path is the lever.
- "Read the firmware first" and "find the UART first" are the correct opening moves.
- Treating it as a **display + source** (Pi on the AV input, touch-panel HID bridge) is a legitimately strong path that sidesteps WinCE entirely.
- Documenting everything publicly is high-value — this model has almost no writeup. (That's what this repo is for.)
