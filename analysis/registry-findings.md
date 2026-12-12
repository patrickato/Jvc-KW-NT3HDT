# Registry extraction — default.hv cracked (2026-12-12)

Decompressed `default.hv` / `boot.hv` / `user.hv` straight out of the NaviNk ROM
with **CEDecompressROM** (KodaSec/wince-decompr, pure-Python LZX) applied to the
known file offsets. Sizes came out exact (default.hv 38846→159744). Hive magic
`EKIM`. Hives archived in `analysis/extracted/hives/`.

## HEADLINE: telnet AND FTP are ENABLED by default, with NO authentication
Read directly from the hive value records under `HKLM\Comm`:

- **`HKLM\Comm\TELNETD`** → `IsEnabled = 0x1`, `UseAuthentication = 0x0`
  → telnet answers and drops straight to an **admin `cmd.exe` shell, no password**.
- **`HKLM\Comm\FTPD`** → `IsEnabled = 0x1`, `UseAuthentication = 0x0`,
  `AllowAnonymous = 0x1`, `AllowAnonymousUpload = 0x1`, `AllowAnonymousVroots = 0x1`
  → **anonymous read/write FTP**.
  (A default `test1` user string sits near the telnetd block, but auth is off so it's moot.)

## What this changes
- **The services side is already done.** The instant the unit has a live network
  interface, telnet (shell) + FTP (anon upload) answer with zero credentials. No
  service-enable step and no flashing are needed for access.
- **The only remaining gate is the NIC driver.** The AX88772 driver is not in ROM
  and there is **no `HKLM\Drivers\USB\LoadClients` entry** for it, so plugging the
  adapter in alone won't bring up an interface. We still need a one-time foothold
  to install the driver (drop `AX88772.dll` + add the LoadClients key) — but that
  is the ONLY thing between us and permanent remote access, and it's a tiny,
  reversible change.
- **Cleanest path:** one UART session (the FTDI) → drop the driver DLL + one
  registry key → reboot → telnet/FTP over Ethernet forever. (Or bake just the
  driver + key into a reflash, gated on the recovery net.)

## Method (reproducible)
`CEDecompressROM(rom[0x11e7bc0:0x11e7bc0+38846], 38846, out, 159744, 0,1,4096)`.
Then CE hive value records are `04 00 04 00 <namelen16> <name-UTF16> <dword>`.

## Still to mine (optional)
- `HKLM\init` Launch/Depend boot order (present; not yet parsed).
- `Clock` keys (3 hits) — likely UI/alarm, not the GPS rollover (that lives in
  DPPathfinderDLL). TBD.
