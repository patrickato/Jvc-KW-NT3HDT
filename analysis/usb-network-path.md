# USB → network path: what the firmware actually supports (ROM-verified)

Date: 2026-12-13. All facts below are read directly from the unit's stock ROM
(NaviNk, software 1.0.009/024) registry hive and module table — not inferred.

## The foothold is already built into the firmware and switched ON
From the stock registry hive (`default.hv`) and module list:
- `Drivers\Launch\NDIS` (NDIS.Dll), `Drivers\Launch\AFD` (AFD.Dll, sockets) — launched at boot.
- Full TCP/IP stack present: tcpstk.dll, tcpipc.dll, afd.dll, winsock.dll, ws2.dll,
  wsock32.dll, netbios.dll, dhcp.dll, iphlpapi.dll, cxport.dll.
- `Comm\Tcpip\Parms` → `EnableDHCP = 1`.
- **`Comm\FTPD`**: `IsEnabled=1`, `AllowAnonymous=1`, `AllowAnonymousUpload=1`,
  `BaseDir=\Windows`, `DefaultDir=\`, `UserList=@*;`. ftpd.dll present.
- **`Comm\TELNETD` + `Services\TELNETD` (TCP-23)**: `IsEnabled=1`,
  `UseAuthentication=0`. telnetd.dll present. cmd.exe + shell.exe present.

=> The instant ANY NDIS interface comes up with an IP, we should have an
unauthenticated telnet shell on :23 and anonymous FTP. No exploit needed for the
foothold; it ships open. The whole problem reduces to "light up one NIC."

## Why the stock ASIX driver can NOT just be dropped in
The adapter driver on the HP (`ax88772b.dll`, real SH4 WinCE5 PE, machine 0x01a6)
uses the **standard Microsoft USB client model**:
- exports `USBDeviceAttach`, `USBInstallDriver`, `USBUnInstallDriver`, `DriverEntry`;
- imports **`USBD.dll`** (RegisterClientDriverID / RegisterClientSettings / Un*),
  plus NDIS.dll and COREDLL.dll.
- Its registry (`project.reg`) binds via `Drivers\USB\LoadClients\2965_30507\...`
  (VID 0x0B95 / PID 0x772B) and `Drivers\USB\ClientDrivers\AX88772B`, with NDIS
  miniport config under `Comm\AX88772B` (DHCP on).

But the unit's firmware has **no standard USB layer**:
- **No `USBD.dll`** module in the ROM (only USBDISK.DLL, the mass-storage client).
- **No host-controller driver** (no ehci/ohci/uhci/hcd module) — the SH7723 on-chip
  USB host is driven monolithically by **`usbhost.dll`**.
- **No `Drivers\USB\LoadClients` tree** in the hive at all.

So `ax88772b.dll` would fail to load here (unresolved `USBD.dll` imports), and even
if forced in, nothing would call its `USBDeviceAttach` with an MS-shaped `USB_FUNCS`
table. The stock driver is a **reference**, not a drop-in.

## How this firmware actually loads USB clients (the injection point)
`usbhost.dll` (registered at `Drivers\Launch\UHD`, prefix UHD, with
LoadClientThread/UnloadClientThread/ReloadClientThread) dispatches via its own table:

    [Drivers\UHD\Detect\10]  Dll=usbhid.dll    Entry=DetectUSBHid
    [Drivers\UHD\Detect\20]  Dll=USBDISK.DLL   Entry=DetectUSBDisk
    [Drivers\UHD\Detect\30]  Dll=usbaudio.dll  Entry=DetectUSBAudio
    (sibling config keys: Drivers\UHD\USBHID / USBDISK / USBAUDIO)

i.e. on device attach it walks Detect\N and calls `GetProcAddress(Dll, Entry)` — a
`DetectXxx` export, an OEM/Fujitsu-Ten convention (mirrors the PCMCIA detect scheme:
`Drivers\PCMCIA\Detect\{10=SERIAL!DetectModem, 60=NE2000!DetectNE2000}`, with
`Drivers\PCMCIA\NE2000 Dll=ndis.dll` — the NE2000 PCMCIA NIC is the in-ROM template
for "detect routine → NDIS miniport").

Our injection pipeline already adds a `Drivers\UHD\Detect\40` entry pointing at a
side-loaded DLL (`\SD\...`). That mechanism is correct and unchanged.

## Revised plan (supersedes "flash stock ASIX + registry")
1. **Prove the chain (cheap, recoverable):** inject `Detect\40 → \SD\ax_poc.dll`
   with a tiny hand-assembled SH4 DLL whose DetectXxx just creates a marker on
   `\SD`. Plug USB → marker appears ⇒ injection + load + execute + version-bump
   force-flash + recovery all proven. Validate our hand-built PE against the real
   `ax88772b.dll` (known-good SH4 WinCE PE) before flashing.
2. **Build the real bridge driver:** a small SH4 driver that implements
   `usbhost.dll`'s Detect ABI on top, drives the AX88772B over usbhost.dll's own
   USB client primitives, and registers an NDIS miniport via ndis.dll (present).
   Two ABI references, both now disassemble-able here (capstone 5 has SH4):
   - `usbhost.dll` + `usbhid.dll!DetectUSBHid` → the Detect ABI + the host's USB
     client/transfer API.
   - `ax88772b.dll` → exactly which transfers + NDIS calls the AX88772B needs.

## Toolchain status
- Disassembly: capstone 5.0.7 (CS_ARCH_SH / CS_MODE_SH4A) — works in-sandbox.
- Assembly: no sh-elf binutils (proxy blocks GNU/sourceware + github codeload +
  anon git). PoC is tiny → hand-assemble SH4 and verify by capstone round-trip.
  PE wrapper built with pefile and diffed against real ax88772b.dll.

## Open confirm (load-bearing)
Driver is AX88772**B** (VID 0x0B95 / PID 0x772B). Need to confirm the user's USB
adapter actually uses that ASIX chip (vs Realtek RTL8152/8153, etc.) before any
chip-specific bridge work.

---

## Detect ABI — recovered from usbhid.dll (2026-12-13, capstone SH4)
Disassembled `usbhid.dll!DetectUSBHid` (ROM rva 0x2078) directly from the XIP ROM:

    DWORD DetectXxx(void *ctx)        // single arg in r4
      if (!fn1(ctx)) return 0;        // fn1 = usbhid-internal probe (is this mine?)
      fn2(ctx, &internal);            // fn2 = usbhid-internal attach/register
      return (DWORD)ctx;              // nonzero handle = claimed; 0 = not mine

- Exports: `DetectUSBHid` (ord 1) + the CE stream interface `UCH_Init/Open/Read/
  Write/Seek/IOControl/Close/Deinit/PowerUp/PowerDown` (prefix UCH).
- usbhid.dll imports ONLY `COREDLL.dll` (by ordinal) and `AstLogApi.dll` — it does
  NOT import usbhost.dll. => the host↔client contract is entirely the `ctx` struct
  the host passes in; the client pulls the USB device handle + any transfer helpers
  out of `ctx`. Mapping `ctx`'s layout (from usbhost.dll's call site) is the one
  remaining unknown for the real bridge.

### Consequences
- **Marker PoC is fully specified now:** export `DetectUSBEthernet(void*ctx)`,
  create a marker on `\SD`, `return 0` (don't claim, so we never disturb real
  device handling), DllMain returns TRUE. One arg, trivial — hand-assemble in SH4.
- **Real bridge (step 2):** reverse `ctx` from usbhost.dll, then either (a) a native
  mini-driver that pulls the USB endpoints from `ctx` and registers an NDIS miniport
  for the AX88772B, or (b) a shim that adapts `ctx` into the MS `USB_FUNCS`/
  `USBDeviceAttach` shape the stock ax88772b.dll already implements.

## Adapter confirmed
User's adapter Hardware ID: `USB\VID_2001&PID_1A02` = D-Link DUB-E100 **rev C1** =
ASIX **AX88772B** silicon (TechInfoDepot; Linux asix maps 2001:1a02→ax88772; Windows
INF = ax88772b.inf). So the HP's AX88772B WinCE driver is the correct chip reference.
NOTE: adapter enumerates with D-Link IDs (2001/1A02), not ASIX default (0B95/772B) —
ASIX documents that their stock driver won't bind to a vendor-custom VID/PID, so our
Detect match / registry binds to **2001/1A02**.
