# Collecting status — what's archived vs. still needed

The build environment can only reach **GitHub** (every other host — jvckenwood.com, driverguide.com,
softpedia.com, archive.org, fccid.io — is firewalled off), so firmware/manual **binaries can't be
pulled automatically**. They have to be downloaded through a real browser and dropped into a
connected folder, then they get verified, organized, and committed here.

## Have ✓

- KW-NT3HDT firmware **v1.0.024.1300** (full package, `firmware/`) — hash-verified, sum-mod-256 confirmed.
- Forensic analysis + scripts (`analysis/`), RE roadmap (`research/`), brainstorm archive (`ideas/`), link index (`docs/LINKS.md`).

## Still needed (drop into the connected folder and they'll be added)

| Item | Why it's useful | Where | Priority |
|---|---|---|---|
| **FCC ASIV1A005 internal photos** | Reads the **exact SoC part number** off the board → settles the die, feeds the crack & UART hunt | https://fccid.io/ASIV1A005 | **High** |
| KW-NT3HD / KW-NT3 / KW-NT1 firmware | Closest siblings; **hash-diff vs ours** to fingerprint the `.mfu` packer; preservation | https://www.jvc.net/cs/car/firmware/ | High |
| User + install/connection manuals | Reference; pinouts if present | https://archive.org/details/manualzilla-id-7141971 | Medium |
| Other NT-series firmware (NT700/800HDT/500HDT/300/310/810HDT/50HDT/30HD/510HDT) | Preservation; cross-gen packer comparison | JVC index above / DriverGuide / Softpedia | Medium |
| **Service manual** (if one surfaces) | Board layout, connector pinouts, test-mode entry — gold for hardware | search needed | High-if-found |
| GPL/LGPL source (KW-NT3 / platform MC13) | Board name, SuperH toolchain, NAND/MTD partitions, update scripts | request form: https://www3.jvckenwood.com/english/download/gpl/request.html | Medium |

## How to add them

1. Download into `C:\Users\patri\Desktop\NT3_HDT\` (any subfolder is fine — it gets sorted).
2. Say the word; each firmware is verified (unzip → structure + `sum%256` + SHA-256), filed under
   `firmware/<model>_<version>/`, listed in `SHA256SUMS`, and committed.

## Can't be committed here (link only)

Big tools stay as links, not files: **Ghidra**, DUMPROM/CE ROM tools — see `docs/LINKS.md`.
