# Network Bring-Up Runbook — getting a telnet/FTP shell on the KW-NT3HDT

Goal: adapter in → ASIX driver loaded → telnet + FTP answering → you're on the
live unit. Nothing flashed; everything here is unplug-to-undo.

Legend: **[SOLID]** = nailed down now · **[BENCH]** = hardware-dependent, filled
in at the first teardown.

## 0. Gather first
- **AX88772 adapter**, USB ID `0b95:7720` (see `networking-unlock.md`). USB **2.0**,
  not 3.0. Confirm on any Linux box: `lsusb` must show `0b95:7720`.
- **ASIX SH-4 driver pack** from asix.com.tw → AX88772 → Drivers →
  "Windows CE 5.0 / Mobile 5 / Mobile 6 … For Renesas US7750R HARP(Aspen) SH4".
  Pack = `AX88772.DLL`, `EHCI.DLL`, `PROJECT.REG`, `RELEASE.PDF`.
- Ethernet cable to your LAN (DHCP). Laptop on the same LAN.
- Pristine stock firmware (already archived in this repo) for rollback.

## 1. Pre-flight on the laptop (ready before the unit is)
Windows (the TUF):
- Telnet client: run as admin → `dism /online /Enable-Feature /FeatureName:TelnetClient`
  (or just use PuTTY in telnet mode).
- FTP: built-in `ftp`, or FileZilla.

Pi/HP (Linux): `sudo apt install telnet ftp` — or `ssh`-style with `nc`.

## 2. First foothold — the one gated step  **[BENCH]**
We need to put the driver file + registry keys on the unit before any network
exists. Best path first:

### 2a. UART serial console (recommended — also your flash recovery net)
1. Open the unit (PROJECT-PLAN "open the case" appendix).
2. Find the debug UART: a 3–4 pad header (GND / TX / RX, sometimes VCC) near the
   SH7723. **[BENCH: exact pads/pinout — identify with a meter/scope/logic
   analyzer at teardown. CE debug UART is almost always 115200 8N1.]**
3. Wire a **3.3V** USB-TTL adapter: GND↔GND, yourRX↔boardTX, yourTX↔boardRX.
   **Do not connect VCC.**
4. From the laptop: `putty -serial COM3 -sercfg 115200,8,n,1,N`
   (Linux: `screen /dev/ttyUSB0 115200`).
5. You should reach a CE debug/console prompt.

### 2b. Removable-media path (no-open-case — only if it works) **[BENCH]**
`USBDISK.DLL` is in ROM, so the unit mounts USB mass storage. If the unit runs a
file manager or anything off the stick, copy the driver + apply the registry from
there. **Unconfirmed — probe at teardown.**

## 3. Install the NIC driver  **[SOLID for files; reg-apply tool is [BENCH]]**
1. Copy `AX88772.DLL` to `\Windows\` on the unit.
2. **Apply `PROJECT.REG` verbatim** — it is authored for this exact chip and
   contains the correct `HKLM\Drivers\USB\LoadClients\…` binding (VID 0x0B95 =
   2965, PID 0x7720 = 30496) plus the NDIS/TcpIp keys. Don't hand-retype these;
   import the file.
   **[BENCH: CE 5.0 has no universal `reg.exe`. Apply via a small reg-import
   utility on the stick, or via the serial debug shell's registry command if
   present. Confirm available tools at first foothold.]**
3. If the stock EHCI chokes on hot-plug, use the pack's `EHCI.DLL` per
   `RELEASE.PDF`.

## 4. Switch on telnet + FTP  **[SOLID — confirmed key paths from the binaries]**
Set these registry values (telnetd/ftpd read them directly — confirmed by RE):
```
[HKEY_LOCAL_MACHINE\Comm\TELNETD]
    "IsEnabled"=dword:00000001
    ; leave "UseAuthentication" unset = open (no password), or configure UserList
[HKEY_LOCAL_MACHINE\Comm\FTPD]
    "IsEnabled"=dword:00000001
    "AllowAnonymous"=dword:00000001
    "AllowAnonymousUpload"=dword:00000001   ; lets you push files in
    "DefaultDir"="\\"
```
If the ROM default registry already enables these (unknown — it's compressed, see
networking-unlock.md), reading them will just show `IsEnabled`=1 already.

## 5. Reboot + connect  **[SOLID]**
1. Reboot. Plug the AX88772 into the unit's USB port, Ethernet to your LAN.
2. Find the unit's IP in your router's DHCP leases (CE hostname is often
   `WindowsCE`).
3. `telnet <unit-ip>` → you should land at a `\>` prompt — that's **CMD.EXE**,
   a real shell (confirmed in ROM).
4. `ftp <unit-ip>` (anonymous) → push/pull files.

## 6. First moves once you're in (back up before changing anything) **[SOLID]**
- `dir \Windows` — confirm the shell.
- Over FTP, pull copies of interesting files into the repo archive.
- Read the live registry around time/GPS — **this is where the clock fix resumes**,
  now observable and testable on the running unit instead of blind-patched.

## 7. Rollback / lose-nothing  **[SOLID]**
- Adapter + driver are non-destructive: unplug the adapter, nothing runs.
- Added registry keys are the only change — delete the keys from §3–4 to revert.
- Full reset: reflash the pristine stock image (repo) with the UART recovery net
  attached.

## Alternate NIC route: WiFi (Ralink RT3070)  **[driver SOLID; config more involved]**
Instead of the USB-Ethernet adapter, a **Ralink RT3070-family** USB WiFi dongle
(USB ID `148f:3070`, also `148f:2870` / `148f:3072`) works — Ralink ships a
prebuilt WinCE 5.0 **SH-4** NDIS driver (RT2870 series, v1.4.x). Trades the cable
for in-truck/remote access.

1. Copy the Ralink driver DLL to `\Windows\` (from the RT2870/RT3070 WinCE5.0 SH4
   pack) and apply its `.reg` verbatim (binds the DLL to `148f:xxxx`).
2. Set the network: SSID + WPA2 key via the pack's registry entries or Ralink's
   `ratool` CLI from the CE shell. (CE Wireless Zero Config handles association
   once the profile is set.)
3. **WPA2 caveat:** CE 5.0 needs QFE20061231 for WPA2. The ~2009 firmware likely
   has it; if it won't associate on WPA2, use a dedicated WPA-TKIP or open IoT
   SSID for the unit.
4. Reboot → associate → DHCP → telnet/FTP exactly as in §5.

**Dongle must be Ralink RT3070-class.** Realtek (RTL8188CUS, RTL8811AU/8812AU)
and Atheros (AR9271) USB WiFi have **no SH-4 CE 5.0 driver** and won't work.
Confirm with `lsusb` → `148f:3070` (or `2870`/`3072`).

**Order of play:** Ethernet first to get in (zero config); move to WiFi once
you're on the box and can set the profile live.

## What's solid vs. pending
- **Solid now:** adapter spec, driver pack, the telnet/FTP enable keys, connect +
  verify, rollback.
- **Fills in at first bench session:** UART pads/pinout, and the on-device
  registry-apply tool. Neither can be nailed from the cloud; both are quick once
  the case is open.
