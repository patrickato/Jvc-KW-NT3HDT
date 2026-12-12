# Clock bug — diagnosis & patch status

## What the bug actually is (diagnosed cold)
The clock resetting to **2008-12-31, 7:00 PM** every boot is **not a miscomputed
GPS date**. 2008-12-31 19:00 in Eastern (UTC−5) is exactly **2009-01-01
00:00:00 UTC** — a round hardcoded default. The unit **rejects the GPS-derived
date** (which reads wrong after the April-2019 GPS week-number rollover) and
**falls back to that 2009-01-01 UTC default** on every start; the RTC then ticks
forward normally during the session ("keeps time once running"). Root cause =
GPS week rollover; mechanism = reject-bad-date → load-default.

## Where the date logic is / isn't
- **Not in `NaviApp.exe`.** NaviApp only *receives* the fix via
  `extDrvRegisterSDReceiveGpsData`. Evidence: no GPS-week/year constant-loads in
  NaviApp `.text` (navi_const.py found none), and the only `D8 07 0C 00`
  (year 2008, month 12) byte patterns in the image sit in the **data-file
  region (28–38 MB), not NaviApp code**.
- **Likely in the GPS-driver path** behind `extDrv…` (a serial/positioning
  driver module), or a time-manager. Next step: identify + reconstruct that
  module (as we did NaviApp/Sysman/MSCApp) and disassemble its date/validation.
- The default (2009-01-01) is **computed at runtime**, not stored as a
  time_t/FILETIME/SYSTEMTIME literal (none found) — so it's built in code
  (e.g. `mov`-ing year 2009 into a SYSTEMTIME), which the owning module's
  disassembly will show.

## Candidate fix shapes (once the routine is found)
1. **Correct the rollover**: add 1024 weeks (619,315,200 s) to the GPS time
   before it's validated — the *right* fix, but needs a code injection.
2. **Widen/shift the accept check** so the post-rollover date isn't rejected —
   easier (constant tweak) but, alone, yields a date 1024 weeks early unless
   combined with (1).
Prefer a literal-pool constant change (length-preserving byte patch) wherever
the routine loads a base/pivot/threshold.

## Safety net (done)
`analysis/scripts/repack.py` — integrity = `sum(bytes)&0xFF` (verified:
MainFw=90, NaviNk=245, HDRFw=120). No-op repack reproduces each `SumList.ini`
**byte-for-byte**; modified repack recomputes the sum deterministically. Any
patch can be packaged into a flashable image.

## Honest flash-gate (rule #1)
*Validating* a date patch means flashing and watching the unit. Blind-flashing a
date routine into a **daily-driver with no hardware recovery path** is exactly
what the brick-avoidance rule forbids. Plan: pin the exact routine statically
(safe), but **land the actual flash only after the UART recovery net exists**
(the teardown the user green-lit), or by knowingly accepting brick risk.

## Scripts
- `scripts/navi_clock.py` — import-table parse + time/GPS API xref (import dir
  is in a compressed section → came up empty; kept for when we extract more).
- `scripts/navi_const.py` — pc-relative constant-load xref + disassembly.
- `scripts/find_default.py` — searches the image for default-date encodings.

## Update — GPS module located (DPPathfinderDLL.dll)
The positioning engine `DPPathfinderDLL.dll` exports `extDrvRegisterSDReceiveGpsData`
(no NMEA strings → GPS arrives as a binary fix). Reconstructed as an SH-4 PE via
`scripts/extract_scan.py`. In its 3.6 MB `.text`:
- Dense GPS-week **`1024` (0x400) modulus** math around `0x16427xx–0x1643cxx`.
- A **calendar routine** (days-per-4-year `1461`, per-century `36524`,
  per-400-year `146097`; `86400` sec/day at `0x17548fc`) around `0x1748xxx` —
  where the date is computed from a day/second count.
- A **year table including all three GPS rollover years (1999, 2019, 2038)** +2042
  around `0x1746d60` — rollover-epoch boundaries/pivots.

**Next target:** disassemble the `0x1748xxx` calendar routine and trace back to the
GPS week→days/seconds feed, to find where the 1024-week rollover offset should be
applied (and isn't). Exact patch + flash still pending (flash gated on recovery net).
