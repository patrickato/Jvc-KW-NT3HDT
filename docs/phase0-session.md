# Phase 0 — First session (execution plan)

Goal: serial shell → full backup → install NIC driver → permanent network access.
Nothing irreversible. One session; everything after is remote. Three-layer safety
by the end: UART recovery net + full backup + stock firmware ZIP.

## A. Laptop pre-flight (before touching the unit)
- Install the FTDI VCP driver (for the USB-TTL adapter).
- Install PuTTY (serial + telnet) and FileZilla (FTP).
- Download the ASIX AX88772 WinCE 5.0 / SH-4 driver pack (AX88772.dll, EHCI.dll,
  PROJECT.REG).
- Have the stock NT3_HDT update ZIP on hand = the flash-recovery image.

## B. Unit access (out of the slot, once; NOT fully removed)
- Slide the unit out of the dash slot (DIN keys/screws). Leave it on the truck
  harness + antenna + GPS so it stays powered and functional, OR bench it on the
  12V supply (B+ and ACC to +12-14V, ground to -).
- The case can't be opened in-dash; this slide-out is the only reason hardware
  access is needed. After the driver is in, you never open it again.

## C. Find + connect the UART
- Open the case. Look for a 3-4 pad header/row near the SH7723 (GND/TX/RX, or TPxx).
- Multimeter: GND = continuity to chassis ground. Power on: TX idles HIGH ~3.3V
  (steady), RX floats.
- FTDI set to 3.3V. Wire: FTDI GND<->board GND, FTDI RX<->board TX, FTDI TX<->board
  RX. DO NOT connect VCC.
- PuTTY serial, 8N1, try 38400 first (SH7723 ref rate); if garbage, 115200/57600/19200.
- Power-cycle, watch for boot log / a `\>` CE prompt (or a bootloader prompt).
  [TBD until open: exact pads + baud.]

## D. First-contact capture (before any change)
- `dir \`, `dir \Windows`, `dir \Storage*` -> map filesystem + storage mounts.
- If the shell has a file-send (ymodem) or dump method, pull the small irreplaceable
  bits now: the live registry hives + key temp\*.ini. If no serial transfer exists,
  these come over FTP right after the driver (step E is a safe reversible bootstrap).

## E. Install the NIC driver (small, reversible bootstrap)
- Get AX88772.dll onto the unit (ymodem over serial, or a USB stick/SD the unit reads).
- Apply ASIX's PROJECT.REG keys (LoadClients binding for VID_0B95 / PID_7720).
  [Reg-apply method depends on what's in ROM: reg.exe, or a tiny cegcc
  RegSetValueEx helper - confirm at the shell.]
- Telnet/FTP are already enabled with no auth (confirmed in default.hv), so NO
  service setup is needed - just the driver.
- Plug the DUB-E100 into the unit's USB; Ethernet to your LAN; reboot.
- Find the unit's IP in your router's DHCP leases -> `telnet <ip>` = shell (no
  password), `ftp <ip>` = anonymous.

## F. FULL BACKUP (the rollback net - before any mods)
- Over FTP (fast): pull the ENTIRE filesystem (\, \Windows, storage), the live
  hives, all .ini/.skn -> to the NAS/laptop. Verify by re-reading.
- Keep stock NT3_HDT.zip as the recovery image.
- Safety now complete. Phase 1 (clock fix, illumination, AV, homebrew) begins.

## Why the driver-install (E) can precede the full backup (F)
A full FS backup is impractical over slow serial, so the driver is the bootstrap
that enables a fast FTP backup. The driver install is additive + reversible
(delete the DLL + key to undo), and we already hold the stock ROM (incl.
default.hv) + the recovery ZIP + the live UART net - so the baseline is preserved
throughout. This stays within "lose nothing."
