# Network driver RE — custom AX88772 client for the TX46036 usbhost

Goal: bring up USB-Ethernet (D-Link DUB-E100 = AX88772, USB `2001:1A02`) so the
**already-enabled, no-auth telnet + FTP** in ROM get a live network interface.
The stock ASIX `ax88772b.dll` can't be dropped in — this image's USB host is a
custom OEM stack, not Microsoft's `USBD`/`LoadClients`. So we write a client that
conforms to *this* host's model. This doc logs the reverse engineering.

Status: **feasibility confirmed, critical path mapped.** Remaining: name the exact
host transport funcs, stand up the SH-4 toolchain, write + build + flash-test.

## 1. The USB host model (confirmed by disassembly)

- `usbhost.dll` is the OEM USB host — PDB path `...\platform\TX46036\target\SH4\retail\usbhost.pdb`.
  It is itself a CE **stream driver** exporting `UHD_Init/Deinit/Open/Close/Read/Write/Seek/IOControl/PowerUp/PowerDown`.
- On device attach it walks the registry **`...\Detect\<N>\{Dll, Entry}`** list
  (seen in `default.hv`: `Detect\{304,204,100}` → `DetectUSBAudio` / `DetectUSBDisk`
  / `DetectUSBHid`, each with its `Dll`). It `LoadLibrary`s each `Dll`,
  `GetProcAddress`es the named `Entry`, and calls it to see who claims the device.
- A claiming client is then run as a **CE stream driver** under its registry
  `Prefix` (USBDISK → `DSK`, usbaudio → `WAV`, usbhid → `UCH`).
- **No `USBD` / `LoadClients` anywhere.** This is why the stock ASIX driver
  (which exports `USBDeviceAttach` and registers via `LoadClients`) never gets
  called.

## 2. The client template — USBDISK.DLL (loads @ VA 0x03700000)

Exports: `DSK_{Init,Deinit,Open,Close,Read,Write,Seek,IOControl,PowerUp,PowerDown}`
+ **`DetectUSBDisk`**.

### DetectUSBDisk(ctx)  — the detect ABI (dead simple)
```
Detect(r4 = ctx):            # one argument: a device context pointer
    if claim(ctx) == 0: return 0        # not ours
    return setup(ctx, <const>)          # returns a non-zero handle
```
So the entry is `HANDLE Detect(void *ctx)` — return handle (claimed) or 0. Trivial
to replicate.

### claim(ctx)  — device matching
Issues a USB **control transfer** (buffer with `bmRequestType`-style `0x80`, etc.),
reads a device/interface descriptor, and matches a **class byte == 0x08
(USB Mass Storage)**. Returns 1/0.
→ **Our AX88772 client matches on `idVendor`/`idProduct` (2001:1A02; also ASIX
0x0B95:772x) instead**, since ASIX NICs are vendor-class, not a standard class.

### setup(ctx) / transport
`setup` and the descriptor/transfer helpers reach the host through **import thunks
in the ~0x01F0xxxx region** (kernel/coredll thunk space). That is the host's
USB control + bulk transfer API — the functions our client reuses for AX88772
register setup (control) and Ethernet frames (bulk IN/OUT). Naming them exactly is
the next RE step (resolver module-base fix).

## 3. Our driver plan (ax88772 client for this host)

1. **Export `DetectUSBEthernet(ctx)`** — read the device descriptor, match
   `2001:1A02`, return a handle.
2. **Register** in the hive: `...\Detect\<N>\{Dll="ax88772.dll", Entry="DetectUSBEthernet"}`
   + a client key with `Prefix` + `Dll` (mirror the USBDISK entry).
3. **On claim:** AX88772 init via USB control transfers (register writes per the
   Linux `asix` driver / the ASIX binary), open bulk IN/OUT pipes.
4. **Register an NDIS miniport** so the in-ROM `ndis`/`tcpstk`/`afd`/`ws2` bind →
   IP (DHCP present) → the already-on telnet/FTP answer.
5. Flash the modified NK image via SD (integrity = 1-byte sum; stock card = rollback).

### The key enabler: debug-to-SD
No console, so we can't watch a driver boot. **First deliverable is a logger** that
writes the driver's progress/errors to a file on the mass-storage volume (USB/SD)
each boot. Turns blind flash-cycles into "boot → pull log → read exactly where it
failed." Without this, blind driver bring-up is intractable.

## 4. References (all in hand)
- `USBDISK.DLL` — the exact client+transport template for THIS host (extract/disasm
  with the scripts below).
- `drivers/ax88772b-wince50-sh4/ax88772b.dll` — ASIX's NDIS+chip logic for this exact
  chip (model is wrong for this host, but the chip init + NDIS glue are the reference).
- Linux `asix` driver (open source) — AX88772 register map / init sequence.
- Toolchain: CeGCC `sh4-mingw32ce` (to stand up; see PROJECT-PLAN sources).

## 5. RE tooling (in analysis/scripts/)
- `re_usb2.py` — extract + CE-decompress a module's sections, dump strings/identifiers.
- `re_disasm.py` — parse a module's export table (offset-scan) + Capstone SH-4A
  disassembly of any export/RVA, with literal-pool annotation.
- `re_resolve.py` — global VA→`module!symbol` resolver (module base = TOC e32_vbase
  for USBDISK; coredll/kernel base needs the ulLoadOffset variant — WIP).
- `files_toc.py` — ROM FILES-table parser.

All operate on `firmware/.../NaviNk_1.0.024.1300.nfu`, run with `python3 -I`.

## 7. BREAKTHROUGH (2026-12-12): in-ROM templates + the ASTLog logging framework

Parsing USBDISK's import table correctly (the e32 data-directory sits at `e32+0x24`
EXP / `e32+0x2c` IMP — a +4 timestamp field was throwing earlier reads off) plus a
full module map changed the plan for the better. Both halves of the driver already
have **working, SH-4-compiled reference implementations inside this ROM.**

### 7a. The USB client model is simpler than feared — no host linkage needed
USBDISK.DLL imports **only `COREDLL.dll` (by ordinal) and `AstLogApi.dll`** — it does
**not** import `usbhost.dll`. So a client never links against the host. The claim
path (`@0x1fe0`) is: open a handle (`@0x31c0`) → control/IO transfer reading 16
descriptor bytes (`@0x319c`) → close (`@0x3148`) → match a class byte `== 0x08`
(mass storage). Those three wrappers are import thunks through the fixed IAT
(`0x01F0xxxx`) into coredll — i.e. standard CE calls operating on a host-provided
context (global at `0x03701224`). **Our client replaces only the match: read the
device descriptor, match idVendor/idProduct `2001:1A02` instead of a class byte.**

Three in-ROM client templates to copy: **USBDISK.DLL** (disassembled), **usbaudio.dll**,
**usbHid.dll** — all detect-callback clients for this exact host.

### 7b. NDIS works here — `Ne2000test.dll` is a full in-ROM miniport
Module map shows **`Ne2000test.dll`** (`...\TX46036\target\SH4\retail\Ne2000test.pdb`)
importing the complete NDIS miniport API: `NdisMRegisterMiniport`, `NdisMSetAttributesEx`,
`NdisMQueryAdapterResources`, `NdisMRegisterInterrupt`, `NdisAllocateMemory`,
`NdisQueryPacket`, `NdisReadNetworkAddress`, `NdisInitializeWrapper`, … So the NDIS
stack is live and a **compile-tested NDIS registration example for this platform
already ships in the image.** (It's an IO-port/IRQ NIC, so only the NDIS glue is the
template, not the bus layer — the bus layer comes from the USB client side.)

Also present and relevant: `atapi.dll`, `sdhc_R2.dll`, `Capture.dll`,
`serial_scif*_sh7723.dll`, `MscDev.Dll`, `GpioSh7723.Dll`, `I2c.dll`.

### 7c. Debug visibility is SOLVED in-ROM — the "ASTLog" framework
The blind-flash problem is answered by an OEM logging suite (integrator = **Fujitsu
Ten**; PDB paths under `C:\fuji\WINCE500\PRIVATE\Automotive\AstLog\`):
- **`AstLogApi.dll`** — exports `AstLogMsg`, `AstLogGetLogId`, **`AstLogSaveEnable`**,
  **`AstLogSaveDisable`**. USBDISK already imports it, so the link pattern is known.
- **`logsaver.dll`** (`LogSaverDriver`) — **saves the log to storage.**
- **`seriallog.dll`** — "Windows Automotive ASTLog **Serial** Output Tool."
- plus `dwatchlatency.dll`, `resusage/dresusage.dll`, `ErrHandServ/Api.dll`.

→ Our driver emits with `AstLogMsg(...)`; we call `AstLogSaveEnable` so `logsaver`
writes it to flash/SD; pull the log after each boot. **No custom SD logger needed.**
(Serial backend exists too, but storage sidesteps the no-UART-header finding.)

### 7d. Revised build strategy (fastest viable path)
A USB-Ethernet CE driver is both a USB client *and* an NDIS miniport (exactly what the
stock `ax88772b.dll` is). So **graft the front-end, keep the back-end**:
- **Front-end (replace):** swap ASIX's `USBDeviceAttach`/LoadClients attach for a
  `Detect(ctx)` entry modeled on USBDISK — match `2001:1A02`, claim, open bulk pipes.
- **Back-end (reuse):** ASIX's NDIS miniport + AX88772 register init (from
  `drivers/ax88772b-wince50-sh4/ax88772b.dll` + the Linux `asix` driver), validated
  against `Ne2000test.dll`'s in-ROM NDIS usage.
- **Instrument** every step with `AstLogMsg` + `AstLogSaveEnable`.

Remaining unknowns are now small: the exact coredll ordinals behind the transfer
wrappers (name them by mapping coredll's export table) and the ctx struct layout
(offsets USBDISK reads from the handle). Neither blocks starting the front-end.

## 8. Honest scope (updated after §7)
A genuine driver-dev project, now meaningfully de-risked: both halves (USB client,
NDIS miniport) have in-ROM SH-4 templates, debug visibility is a solved in-ROM
facility (ASTLog→LogSaver), the attach ABI is trivial, and the chip is documented.
The real remaining cost is the **build environment** — a CE 5.0 SH-4 cross-toolchain
(CeGCC `sh4-mingw32ce` or the MSVC CE5 SH4 compiler) — which must be stood up on a
dev box (it won't come up inside this analysis sandbox). Once it's up: write the
front-end, graft the back-end, flash, read the ASTLog, iterate. Low brick risk —
stock restore every flash.
