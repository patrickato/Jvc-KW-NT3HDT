# AX88772B — Windows CE 5.0 NDIS driver (SH-4 binary)

USB-to-Fast-Ethernet NIC driver used to bring networking up on the JVC
KW-NT3HDT (Renesas SH7723 / SH-4A, Windows CE 5.0). Preserved here because
ASIX's download site buries this build behind a JS wizard and mislabels
entries (one "CE 5.0 SH4" link there actually served the AX88179 Gigabit
driver).

**Package:** `AX88772B_WinCE50_Driver_v1.0.2.0_Binary_SH4`
**Source:** ASIX Download Center (asix.com.tw), AX88772-family driver list.
**License:** ASIX proprietary driver, redistributed here unmodified for
personal preservation/reference only.

## Verified contents

| File | Bytes | Notes |
|------|-------|-------|
| `ax88772b.dll` | 45056 | NDIS miniport. PE machine **0x01A6 = SH4**, subsystem **9 = WINDOWS_CE_GUI** ✅ |
| `ehci.dll` | 63488 | ASIX USB 2.0 host-controller (EHCI) fix. Also **SH4 / WINDOWS_CE_GUI** ✅ Only needed if the stock CE EHCI has the USB2 hot-swap bug. |
| `project.reg` | 8944 | Registry: ClientDrivers + Comm NDIS entries + driver Parms. |
| `project.bib` | 814 | ROM module entry (`ax88772b.dll ... NK SH`). |
| `Release.pdf` | 984442 | ASIX install guide + changelog. |
| `CETK_Log/` | — | ASIX's CETK one-card / two-card test logs. |

Architecture was confirmed by reading the PE COFF header (machine type
`0x01A6`), not by trusting the folder name.

## Target adapter

D-Link **DUB-E100**, USB ID **`VID_2001 & PID_1A02`** (hardware IDs read
from the live adapter). AX88772-family Fast Ethernet chip.

## CRITICAL install note — binding to this adapter

As shipped, `project.reg` only registers ASIX's **default** USB ID
(`0B95:772B` → the `2965_30507` LoadClients key). It will **not** auto-bind
to the D-Link DUB-E100 (`2001:1A02`). CE would load the DLL but never attach
it to the NIC.

Add a LoadClients entry for the real adapter ID (CE writes USB IDs in
**decimal**: `0x2001` = 8193, `0x1A02` = 6658):

```
[HKEY_LOCAL_MACHINE\Drivers\USB\LoadClients\8193_6658\Default\Default\AX88772B]
    "DLL"="AX88772B.DLL"
    "Prefix"="ASX"
```

This is additive and reversible — delete the key to undo. The rest of the
ASIX `Comm\AX88772B*` entries apply as-is.

## Compatibility caveat

This is the 772**B** build. `2001:1A02` is a later-rev DUB-E100 that is very
likely a 772B; even if the silicon is a plain 772/772A, this driver shares
the family core and should drive it. If it refuses to initialize, the
exact-match fallback is the plain "AX88772" CE 5.0 SH4 build.
