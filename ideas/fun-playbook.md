# Fun Capabilities Playbook (software-only, teardown deferred)

What's actually achievable and *fun* with the owned JVC KW-NT3HDT (SH-4A /
WinCE 5.0), ranked easy→absurd, with real tools and honest performance. Physical
teardown/UART/NAND is a separate later phase and intentionally not here.

**Core strategy:** light up the **network first**, then treat the head unit as a
thin scriptable 800×480 display that a **Raspberry Pi** feeds. Almost no
off-the-shelf CE homebrew ships as a native SH-4 binary, so most wins come from
(a) your own `sh4-mingw32ce` builds and (b) Pi co-processing — not from old CABs.

## Ranked ideas

| # | Idea | Effort | SH-4 status |
|---|---|---|---|
| 1 | Network bring-up (ASIX AX88772) → telnet/FTP/HTTP | Low | **Native SH4 driver exists** |
| 2 | Pi composite + audio into the AV/VIDEO-IN input | Low | No CE code needed |
| 3 | Custom boot animation + startup sound (HKLM\Init chain) | Low–Med | Your own code |
| 4 | UI reskin / dark theme (resource-bitmap swaps) | Med | Patch existing PEs |
| 5 | CERDisp remote screen + control over the network | Med | Build in Platform Builder 5.0 |
| 6 | OBD-II gauge app (ELM327) | Med | Your own code |
| 7 | Pi-rendered NOC / ADS-B / scanner dashboard viewer | Med | Your own code |
| 8 | MorphGear retro gaming (needs a `gx.dll` GAPI shim) | Med–High | SH4 CAB exists |
| 9 | Doom on the dash (doomgeneric port) | Med–High | Recompile |
| 10 | TCPMP media player SH-4 port | High | Recompile |
| 11 | Hardware H.264 via the SH7723 VPU | Research | Undocumented middleware |
| 12 | IRC bot / MUD / "car radio as a server" | Med | Your own code (Winsock is in the image) |

## Toolchain (the force multiplier)
- **`sh4-mingw32ce`** (palian-tech/cegcc-build) — modern GCC (9.3 and 16.2),
  Microsoft SH-4 calling convention, FPU ABI (`-m4-single` ≈ MS `/Qsh4`),
  `sh4-mingw32ce-gdb` + QEMU. One-liner builds via their Docker image.
- eVC++ 4.0 SP4 / Platform Builder 5.0 for the classic path + catalog components
  (e.g. CERDisp remote display).
- `dumprom` + `viewbin`/`cvrtbin` to extract CE ROM modules; any PE resource
  editor (Resource Hacker) for bitmap/UI swaps; then re-pack + fix our checksum.
- **Closest living precedent:** `developerfromjokela/leafsdtools` — a toolbox for
  Clarion SH-4 CE head units; palian-tech added an SH-4 build. Read its Makefile
  + compat shims.
- Our exact unit's recon thread: XDA "[Q] Windows CE 5.0 for Automotive Hacking"
  (davidew98) — covers the hives (`boot.hv`/`default.hv`/`user.hv`) and the
  no-SD-autorun finding.

## Track notes (highlights)

**1. Networking — do this first.** ASIX ships a real **SH-4 CE 5.0 NDIS driver**
for the AX88772/AX88772A (v1.0.15.0, built for a Renesas SH4 reference board) —
drop `ax88772.dll` + its registry keys into the image, set a static IP, and the
built-in `telnetd`/`ftpd`/`httplite` come alive. Buy a *genuine* AX88772A/B
dongle so the VID/PID matches. (Unverified on SH7723 specifically, but very
likely.) Remote control: build **CERDisp** (device) + CERHost (PC) to mirror and
drive the screen over Ethernet. WiFi: don't fight native SH-4 WiFi drivers — use
a travel router or a **Pi Zero 2 W as an Ethernet↔WiFi bridge** (which doubles as
the SDR/OBD co-processor).

**2–3. Boot flair.** CE has no standard boot splash (the pre-kernel logo is
JVC's bootloader — leave that alone, it's the brick zone). The safe path: an
**Init-chain animator** at e.g. `Launch45` (after GWES), call
`SignalStarted()` immediately, draw frames with a DIB section, `PlaySound()` a
WAV, exit when the JVC shell window appears. Dark reskin = recolor the resource
bitmaps **keeping exact dimensions + bit depth** (the UI blits hard-coded sizes),
and match the unit's button-illumination color to the palette.

**4. Direct-framebuffer demoscene.** Budget ≈ 35 CPU cycles/pixel at
800×480·30fps. Table-driven effects (plasma/fire/tunnel/starfield) at 400×240
pixel-doubled to RGB565 are comfortably real-time; use `-m4-single` + SH-4 FPU
vector ops (`fipr`/`ftrv`). The Dreamcast SH-4 demoscene (e.g. "Chroma Circuit")
is idea/math inspiration — its PowerVR/AICA code won't run here.

**6/7. OBD gauges + dashboards (best first app).** ELM327 over a Pi→TCP bridge is
the robust path (clone-ELM quirks stay on Linux via python-OBD). Our own SH-4 CE
app draws a dark analog cluster from mode-01 PIDs (RPM `010C`, speed `010D`,
coolant `0105`, load `0104`, MAP `010B`, MAF `0110`, voltage `0142`, DTCs
`03`/`04`), 10–15 Hz, big touch zones. Reuse that render loop for the
**Pi-framebuffer push** viewer (see below).

**8. Retro gaming.** MorphGear ships an **SH-4 CAB** (modules: NES, SNES, Genesis,
GB/GBC/GBA, SMS, Game Gear, PC-Engine) but its engine wants GAPI (`gx.dll`), and
no SH-4 `gx.dll` exists → **write a ~300-line `gx.dll` shim** (report 800×480
RGB565, back it with a DIB section, BitBlt on EndDraw). That shim unlocks a whole
era of GAPI games. Realistic perf at 400 MHz (all-C cores): NES/GB/SMS/GG/PCE
full speed; Genesis ~half (frameskip 2–3); SNES frameskip 2–4 (no Mode7/SuperFX);
GBA basically a curiosity. Input: resistive touch is single-touch (bad for
action) → a **Pico reading a real controller** that injects keys via
`keybd_event()` is the move.

**9/12. Boot-to-Doom + tiny servers.** No SH-4 Doom exists; port **doomgeneric**
(implement 6 `DG_*` functions) — a 400 MHz SH-4A renders 320×200 well above
35fps; integer-2× blit to 640×400 letterboxed. Put it at `Launch45` to boot into
E1M1. `httplite` already serves pages → add a JSON endpoint reporting GPS/HD-Radio
metadata/OBD; an IRC bot (~300 lines Winsock) that announces "engine started."

**RF / "more signals, farther."** Honest truth: an amplified antenna only helps
specific loss cases and can overload the front end; HD Radio has a digital cliff
amplification can't fix. The real upgrade = **RTL-SDR on a Pi**: ADS-B
(readsb + tar1090, dark map), trunked/P25 (OP25 boatbod on a Pi 4), NOAA Weather
Radio/airband/FM-DX with RDS. (Note: NOAA APT weather sats were decommissioned in
2025 — 137 MHz is now Meteor-M LRPT via SatDump.) The **Flipper Zero** is the
"replay/emulate a known protocol" hands to the SDR's wideband eyes — own devices
only, in the shielded room. Get it on the dash via the Pi-framebuffer push.

**Pi-into-dash specifics (important).** Use **VIDEO IN / LINE IN**, not the
camera input, for a "Pi screen" that isn't tied to reversing. The camera view is
triggered by the reverse-gear lead (you *can* force it with a Pi/Pico relay, but
faking reverse breaks Street Director's dead-reckoning — parked only). Composite
is **480i (soft text)** so design big/high-contrast. The **touchscreen belongs to
CE, not the Pi**, so Pi feeds are look-only unless you build a touch-forwarding
bridge (a transparent CE app that forwards taps to a uinput daemon — stretch
goal). Pi 4 composite: `enable_tvout=1` + `sdtv_mode=0`; Pi Zero from the TV pad.
Best combo cable: Pi 4's 4-pole 3.5 mm carries composite video + stereo audio →
one cable = tar1090 on screen + scanner audio through the speakers.

**Pi-framebuffer push (the most useful "wild" idea).** Pi renders *any* dashboard
(Grafana, tar1090, home-lab NOC, OP25 talkgroup) to an 800×480 RGB565 buffer,
zlib-compresses it; our CE viewer `inflate()`s (zlib is already in the image) and
blits. Dark dashboards compress great → several fps even over USB-speed Ethernet.
Turns the head unit into a network display for anything Linux can draw.

## Suggested sequence
1. **Network:** genuine AX88772, inject the SH-4 driver, static IP, confirm
   telnet/ftp/http, run a `hello-sh4.exe`.
2. **Pi as display:** Pi 4 composite+audio → VIDEO IN, tar1090 dark map.
3. **Boot flair:** Init-chain animator + WAV; start the dark reskin.
4. **First real app:** OBD gauge over the Pi TCP bridge; reuse its loop for the
   framebuffer viewer.
5. **Games:** write `gx.dll`, test MorphGear; port doomgeneric.
6. **Research:** map JVC's VPU interface for hardware H.264 (≤VGA Baseline).

## Honest caveats
- **SH-4 recompile tax:** most CE homebrew is ARM/MIPS/SH3; SH-3≠SH-4 binary
  (machine type 0x01A2 vs 0x01A6) — expect to rebuild.
- **Unverified on SH7723:** the ASIX driver (built for SH7750R), MorphGear's SH4
  module DLLs, and the GAPI dependency. Plausible, not confirmed.
- **VPU:** SH7723 datasheet caps it at VGA Baseline, which conflicts with the
  D1@25fps figure — verify empirically; it's reachable only through JVC's
  undocumented middleware.
- Composite is 480i; touch stays with CE; video-in is parking-brake gated
  (parked experiments only).

## Sources
- SH-4 CE toolchain: https://github.com/palian-tech/cegcc-build
- LeafSDTools (Clarion SH-4 CE precedent): https://github.com/developerfromjokela/leafsdtools
- Our unit's recon thread: https://xdaforums.com/t/q-windows-ce-5-0-for-automotive-hacking.1114425/
- MorphGear (SH4 CAB): https://www.hpcfactor.com/scl/1042/MorphGear/MorphGear/version_2.1
- TCPMP source: https://github.com/Erikhht/TCPMP
- doomgeneric: https://github.com/ozkl/doomgeneric
- KallistiOS (Dreamcast SH-4): https://github.com/KallistiOS/KallistiOS
- tar1090 (ADS-B): https://github.com/wiedehopf/tar1090 ; OP25: boatbod fork
- OpenAuto/Crankshaft (Pi Android Auto): https://opensource.com/article/18/3/openauto-emulator-Raspberry-Pi
- sh3-emu (runs a Clarion AutoPC — "car PC inside a car PC"): https://github.com/Gadgetoid/sh3-emu
