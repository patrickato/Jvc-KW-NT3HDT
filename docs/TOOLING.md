# Tooling — what to equip for the project

What would make the reverse-engineering and modding go faster, split by who provides it.

## Already in place

- **GitHub repo** attached with push access (this repo). Enough for issues/releases/version control.
- Cloud analysis env: Python + numpy + pycryptodome; the scripts in `analysis/scripts/`.
- **File bridge to the Pavilion** (keep the Claude desktop app open there) — lets staged files be
  verified and pushed. Keep the `NT3_HDT` folder connected.

## Software to install (on `tuf` or the Pavilion)

- **Ghidra** (free, NSA) — the main tool. It has the SH-4 target built in (`SuperH4:LE:32:default:windows`, PE machine `0x1A6`). https://github.com/NationalSecurityAgency/ghidra
- **rizin / Cutter** or **IDA (SH-4 module)** — second opinion disassembler; rizin supports SuperH and scripts well.
- **010 Editor** or **HxD** — hex/template editing for the container + repack.
- **Windows CE ROM tools** — DUMPROM / viewbin / cvrtbin (Platform Builder) or an open `romtools` port, for once the JKCE wrapper is peeled.
- **A serial terminal** — PuTTY / minicom / `tio` — for the UART console.
- **Python** with `construct` (binary parsing) — to build the `.mfu` decoder once the algorithm is read out of Ghidra.

## Hardware to source (your wheelhouse — garbage/e-waste/cheap)

- **USB-TTL serial adapter, 3.3 V** (CP2102 / FT232 / CH340) — for the debug UART. (Your **Flipper Zero** can also sniff/bridge UART for the first look.)
- **Cheap 8-ch logic analyzer** (the $10 clones) — to catch the GPS↔SoC and tuner I2C/SPI lines.
- **Bench 12 V supply, ≥10 A** — never flash in the dash.
- **FAT32 SD/SDHC cards (several, ≤32 GB)** — the recovery/daily/experimental "cartridge" set.
- Later / optional: a **NAND reader/programmer** (chip-off recovery), and — only if JTAG becomes necessary — a Renesas **E10A (H-UDI)** SH-4A debugger (rare/pricey; UART+NAND usually suffice).

## Claude-side skills that help (invoke when relevant)

- **`anthropic-skills:docs`** — turn findings into shareable writeups.
- **`anthropic-skills:pdf` / `pdf-reading`** — pull pinouts/text out of the manuals & FCC PDFs once we have them.
- **`superpowers:writing-plans`, `test-driven-development`, `systematic-debugging`** — for building and validating the `.mfu` decoder as a real little software project.
- **`anthropic-skills:skill-creator`** — to package the finished `.mfu` decoder as a reusable skill/tool.
- **`finecomb` / `engineering:code-review`** — review the decoder/patcher before we trust it against hardware.

## Connectors / MCP

- None strictly required. GitHub (connected) covers the archive. If you later want calendar
  reminders or email summaries for the project, those connectors exist but aren't needed for the RE.

## What I need from you (to be maximally effective)

1. Keep the Pavilion connected (desktop app open) so I can stage & push.
2. Get the **FCC board photos** (or open the unit and photograph the main SoC) → I read the exact part number.
3. Download the sibling firmware + manuals into the connected folder → I verify & commit them (see `COLLECTING.md`).
4. When ready for hardware: the **UART boot log** and eventually a **NAND dump** — those are the two artifacts that unlock the `MainFw` crack end-to-end.
