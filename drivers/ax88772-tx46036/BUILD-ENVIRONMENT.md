# Build environment — how to compile ax88772.dll (CE 5.0 / SH-4)

This is the one remaining blocker. The driver source is ready; it needs a **CE 5.0
SH-4 PE toolchain _plus_ the CE NDIS DDK headers**. Two real paths — read both, then
pick A.

## The honest requirement
`ax88772_detect.c` `#include`s `<windows.h>` and `<ndis.h>` and calls the NDIS
miniport API (`NdisMRegisterMiniport`, `NDIS_MINIPORT_CHARACTERISTICS`, …). Those
NDIS **DDK** headers ship with Microsoft Platform Builder / the CE 5.0 DDK — they are
**not** in the open CeGCC toolchain. So the compiler alone isn't enough; you need the
DDK headers too. That makes Option A the realistic path for the full driver.

## Option A — Platform Builder for Windows CE 5.0  (recommended; the OEM's own env)
The ROM's PDB paths (`C:\WINCE500\platform\TX46036\target\SH4\retail\…`) show the unit
was built with **Platform Builder 5.0**, SH-4 retail. Reproduce that:

1. On a **Windows dev box** (your TUF or the Pavilion — PB 5.0 is Windows-only; a Win7
   or XP VM is the path of least resistance).
2. Install **Microsoft Platform Builder for Windows CE 5.0** and, during setup, select
   the **SH4 (SHx)** CPU build tools. This gives you the SH-4 C compiler, `<ndis.h>` +
   the CE DDK, and the `build`/`nmake` + `romimage`/`makeimg` tooling.
3. Create a minimal CE 5.0 OS design for an **SHx** target (any SH4 BSP — it's only to
   get the SH4 build context and DDK), or build the driver as a standalone DDK project:
   - Put `ax88772_detect.c` in a project dir with a `sources` + `makefile.inc`
     (`TARGETNAME=ax88772`, `TARGETTYPE=DYNLINK`, `DLLENTRY=DllMain`,
     `TARGETLIBS=$(_COMMONSDKROOT)\lib\$(_CPUINDPATH)\ndis.lib coredll.lib`).
   - Open a **CE 5.0 SH4 retail** build window; run `build -c`.
4. Output: **`ax88772.dll`** (SH-4 PE). Sanity-check it matches the stock modules:
   `PE machine 0x01A6` (SH4), subsystem `9` (WINDOWS_CE_GUI) — same as
   `drivers/ax88772b-wince50-sh4/ax88772b.dll`.

## Option B — CeGCC `sh4-mingw32ce`  (open, but DDK-less)
`https://github.com/palian-tech/cegcc-build` builds a Linux/Windows-hosted
`sh4-mingw32ce` GCC targeting CE PE. Good enough to compile the **USB-client
front-end** (`DetectUSBEthernet`, descriptor match) against w32api. **Not** enough for
the NDIS back-end without hand-reconstructing the NDIS miniport structs/prototypes from
the DDK docs. If you go this way, build the front-end first (provable via ASTLog that
it claims the device), then tackle NDIS headers separately.
```
sh4-mingw32ce-gcc -O2 -shared -Wl,--subsystem,windowsce \
    -o ax88772.dll ax88772_detect.c -lcoredll         # + -lndis once headers exist
```

## Verified: not buildable in the cloud analysis sandbox
No SH toolchain present, host binutils has **no SH/SH4 target** (x86 only),
`gcc-sh4-linux-gnu` absent from apt, and no CE NDIS DDK. Build on the Windows dev box.

## Test loop (safe — stock reflash is the net)
1. Build `ax88772.dll`; package per `README.md` (reg + bib + repack + SumList).
2. Flash the candidate SD. Boot with the DUB-E100 plugged in.
3. **Read the ASTLog** (enable `AstLogSaveEnable`; pull the saved log) to see exactly
   how far `DetectUSBEthernet` got — claim, descriptor, NDIS register.
4. If anything's wrong, **reflash the stock SD package** → fully reverted (bootloader is
   never written; stock restore is byte-verified). Iterate.

Nothing here can hard-brick the unit: the field-update package never touches the
bootloader, and stock reflash is a confirmed one-shot rollback.
