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
