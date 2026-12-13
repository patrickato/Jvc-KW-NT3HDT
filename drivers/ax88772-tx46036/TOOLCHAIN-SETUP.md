# Complete toolchain setup — eVC4 + CE 5.0 SDK (SH-4), step by step

Goal: a working build of **`ax88772.dll` for SH-4 Windows CE 5.0**. This is the robust
fallback path. (I'm separately attempting to build the PoC DLL in the cloud workspace so
you can skip all of this for the first test — if that lands, use it and keep this for the
real driver stage.)

Pick a host: your **TUF** (do it yourself — recommended; fastest) or the connected HP
(I can drive the build step here once it's installed). Either way the dev tools run inside
a **Windows 2000/XP VM**, because eVC4 is 20-year-old software.

---
## Step 1 — Host prep: VirtualBox + a Windows 2000/XP VM
1. Install **VirtualBox** on the host. On modern Windows the clean way is PowerShell
   (admin): `winget install -e --id Oracle.VirtualBox`  (or grab it from virtualbox.org).
2. Get a **Windows XP (or 2000) guest**. Two options:
   - **Fast path:** hpcfactor.com hosts a *pre-built* "Windows CE Development VM" with
     eVC4 SP4 already installed and configured (free account to download). If you use
     that, Steps 2–3 are already done — skip to Step 4. (There's at least a Japanese
     build; check for an English one, or just use it — the IDE is English.)
   - **Manual path:** install Windows XP SP3 in a new VM (2 GB RAM, 20 GB disk is plenty),
     then continue to Step 2.
3. Snapshot the clean VM in VirtualBox ("clean-xp") so you can roll back if an installer
   makes a mess.

## Step 2 — Install eMbedded Visual C++ 4.0 + SP4  (skip if you used the pre-built VM)
Install **inside the VM**, in this order:
1. **eMbedded Visual C++ 4.0 (base).** Free from Microsoft originally; now via the
   **Microsoft Download Center Archive** (legacyupdate.net), **hpcfactor.com**, or
   **WinWorld**. Installer: `evc4.exe`. Install key (was public): `TRT7H-KD36T-FRH8D-6QH8P-VFJHQ`.
2. **eVC4 Service Pack 4** (`evc4sp4.exe`) — install on top. This is what adds **CE 5.0**
   targeting. (Published 2004; same archive sources.)
3. **(If SH4 is missing as a CPU later)** apply the **eVC4 "SH4 Compiler Update 5625"**
   (hpcfactor). Some eVC4 builds need this to expose SH4 codegen.

> Tell me if a link 404s — I'll pin a current working mirror rather than have you hunt.

## Step 3 — Install the Windows CE 5.0 Standard SDK  (skip if pre-built VM)
1. Download **`STANDARD_SDK.msi`** — still live on **microsoft.com/download, id `17310`**
   ("Windows CE 5.0: Standard Software Development Kit").
2. Run it in the VM. This registers a **"STANDARDSDK_500"** WCE configuration in eVC4 with
   the CE5 headers (`windows.h`) and `coredll` import libs.

## Step 4 — Build the PoC DLL
1. Copy `ax88772_poc.c` (in this folder) into the VM.
2. eVC4 → **File ▸ New ▸ Projects ▸ WCE Dynamic-Link Library**, name `ax88772`,
   location your choice → **"An empty DLL project"** → Finish.
3. **Project ▸ Add to Project ▸ Files** → add `ax88772_poc.c`.
4. Top toolbar dropdowns — set the active configuration:
   - WCE config: **STANDARDSDK_500** (or the SH4 SDK you installed)
   - CPU: **Win32 (WCE SH4) Release**  ← this is the SH-4 selector
5. **Build ▸ Build ax88772.dll** (F7). Output lands in the project's
   `SH4Rel\ax88772.dll`.

## Step 5 — Verify it's really an SH-4 CE DLL
Open the DLL in a PE viewer (CFF Explorer, or `dumpbin /headers` if you have VS), confirm:
- **Machine = `0x01A6`** (SH-4)
- **Subsystem = `WINDOWS_CE_GUI` (9)**
Same values as the stock `drivers/ax88772b-wince50-sh4/ax88772b.dll`. If they match, the
DLL is loadable by the unit. Hand it back to me (drop it in `NT3_HDT`) and I'll package it.

## Step 6 — Flash (my recipe, coming)
I'm pinning how the unit ingests an SD update + how to inject the `Detect\400` key into the
ROM hive. You'll get a copy-paste recipe. First we confirm your stock-restore SD undoes a
flash, then flash the PoC, plug in a USB device, and read the ASTLog for
`AX88772-PoC: DetectUSBEthernet invoked`.

---
### Later: the real driver needs more than this
eVC4 + Standard SDK builds the PoC and the USB-client front-end. The **NDIS miniport**
back-end needs the NDIS **DDK** headers, which come with **Platform Builder CE 5.0** (a
heavier, separate install). We cross that bridge only after the PoC proves the approach.
