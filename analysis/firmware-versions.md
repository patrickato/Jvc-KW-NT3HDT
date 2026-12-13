# KW-NT3HDT firmware versions — map, change log, and acquisition

## This unit (confirmed from the Vehicle Information screen, 2026-12-13)
- **Unit Name:** KW-NT3HDT
- **Software:** **1.0.009.1300**  ← the earliest shipping build (Aug 6, 2010)
- **Database (map/POI):** 0.0.065.1300
- Serial: 145X0865

So the unit runs the **oldest** firmware JVC lists. Good for the plan: already on the
unit, and any later official build is a supported forward-flash (clean downgrades are
not) — so the recovery path is "flash a later stock version," and **024 is available
right now** (repo + mirrors) as that escape hatch.

## Version line — KW-NT3HDT, US region (`.1300`), newest → oldest
| Version | Date | Change notes (JVC change history) |
|---|---|---|
| 1.0.024.1300 | 2011-05-10 | HD Radio Artist Experience improvement |
| 1.0.023.1300 | 2011-04-27 | TMC-message stability; POI-search result accuracy; WMA/WAV playback; Bluetooth-call stability |
| 1.0.022.1300 | 2011-02-10 | Added HD Radio Artist Experience; changed POI-name search process + results display. **Likely the interim build JVC pulled after bricking units — treat as suspect.** |
| 1.0.013.1300 | 2010-09-17 | DROID X reset fix; Bluetooth ringtone volume |
| 1.0.009.1300 | 2010-08-06 | Vicinity-On-Route results; 3D-view stability; Total Traffic HD layout; POI-search stability; weak-signal HD audio; Bluetooth HFP audio. **← on this unit.** |

Source: JVC change-history page (live, but downloads are dead):
https://www3.jvckenwood.com/english/car/support/navi/nt3hdt/download_soft.html

Sibling lines (different models, NOT drop-in): KW-NT3HD = `.1600` (Canada), KW-NT3 =
`.1500` (EU). Same package format (`.mfu`/`.nfu`/`.hfu` + `SumList.ini`).

## Acquisition status (verified 2026-12-13)
- **1.0.024.1300** (latest) — in this repo; mirrored as `NT3_HDT.zip` (21.5 MB) on
  DriverGuide (driver id 1867723) and Softpedia. Direct links are JS buttons; files
  serve on click-through.
- **009 / 013 / 022 / 023** — NOT on any live mirror (JVC overwrote one download per
  release; Softpedia/DriverGuide/GitHub carry only 024). JVC's own site is dead for
  the files. Historical copies live on the **Internet Archive**:
  - CDX list of every archived JVC NT3 zip:
    `https://web.archive.org/cdx/search/cdx?url=www3.jvckenwood.com*&matchType=domain&filter=original:.*NT3.*zip&collapse=digest&output=text`
  - Raw file for a line: `https://web.archive.org/web/<timestamp>id_/<original-url>`
  - Page snapshots across dates: `https://web.archive.org/web/2011*/https://www3.jvckenwood.com/english/car/support/navi/nt3hdt/download_soft.html`
  (Method not tested from the workspace — fetch tool is blocked from archive.org.)

## Why collect them (the real reason, not "early = more vulnerable")
Every version is equally open to modding: no signatures/crypto on any build, integrity
is a one-byte `SumList.ini` sum, and even the latest (024) still ships ftpd/cmd/shell.
So early-vs-late buys no extra "vulnerability." The payoff of a version diff is finding
a **config, service, or autorun key an early build has that JVC later stripped** — a
possible foothold. Priority diff: **009 (this unit) vs 024 (repo)** = the unit's whole
software lifespan. Best mod base = the unit's own dumped 009 image, once FTP is up.
