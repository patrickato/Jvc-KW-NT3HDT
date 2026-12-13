# JVC KW-NT3HDT — Master Project Plan & Option Space

This is the control document for the whole project: what we can do, what we
will/won't do, and the order to do it in. It pairs with `analysis/` (the
reverse-engineering) and `ideas/` (raw idea dumps, incl. Venice AI's list).

**Read it biggest-decision-first.** Tier 0 forks change everything downstream;
Tier 1 are the build tracks; Tier 2 are small yes/no tweaks. Appendices carry
the BOM, the buy-another-radio list, removal/bench wiring, and the
open-the-case analysis.

---

## What we've already proven (the foundation)

- The unit is a **Windows CE 5.0 computer** on a **Renesas SH7723 (SH-4A,
  little-endian, ~400 MHz)** — CPU confirmed from the firmware itself.
- Firmware has **no encryption and no signatures**; integrity is a trivial
  additive checksum. We can patch, re-checksum, repack, and reflash via SD.
- All **111 OS modules + 121 files** are enumerated; `NaviApp`, `Sysman`,
  `MSCApp` are extracted as SH-4 PEs and **disassemble in-session** (Capstone).
- Full detail: `analysis/navink-crack.md`.

Bottom line: there is nothing left protecting this box. The only hard limits
are **the CPU architecture (SH-4, so most CE homebrew must be recompiled)** and
**no hardware recovery path while the case stays shut** (a bad bootloader
flash = permanent brick).

---

# TIER 0 — The defining decisions

These five decide the whole shape of the project. Everything in Tier 1/2
depends on them.

## D1 — What is this unit FOR, and where does it live?
- **A) Daily driver, stays in the truck** — goal is "make the stock experience
  better and fix what's broken" (clock, splash, UI, media, gauges).
- **B) Bench unit** — pull it out, rack-mount it in the 10" bench rack, run it
  off the DC supply; it becomes an SH-4A CE computer / RE target / lab widget.
- **C) Both over time**, or **split**: get a cheap modern radio for the truck
  (see D2) and retire *this* one to the bench.

**My recommendation: C (split).** The JVC is a phenomenal *bench/experiment*
platform but a mediocre *daily* unit by 2026 standards (no CarPlay/Android
Auto, SD-era media, no modern web). A $100-ish modern ownable unit gives you a
great daily driver AND frees this one to be hacked without the stakes of "my
car radio must work tomorrow." It also means a brick costs nothing.

## D2 — This unit only, or buy a second (modern, also-ownable) radio?
If you want CarPlay/Android Auto and app freedom in the truck, a cheap
rootable Android double-DIN is the move (Appendix B). It does **not** compete
with the JVC project — it *enables* it by de-risking the JVC.

**My recommendation: buy one** (used PX6 or UIS7862 off Marketplace, ~$60-150).
Daily driver solved; JVC goes to the bench guilt-free.

## D3 — Open the case, or keep it sealed?
Opening buys the one thing we don't have: a **hardware recovery/unbrick path**
(UART serial console + NAND access), plus a **full raw-NAND backup** for the
archive and the option of internal mods (WiFi/BT module, extra I/O). Cost: risk
of physical damage and your long-standing "don't open it" rule. Full analysis
in Appendix D.

**My recommendation: tied to D1.** If it becomes a **bench unit**, *open it* —
the recovery net turns every risky experiment (including OS replacement) into
"flash freely, unbrick if needed," and a NAND dump is the ultimate archive. If
it stays the **daily driver**, keep it sealed and stay software/SD-only.

## D4 — Own the stock CE OS (patch & extend), or boot to your own software?
> Full breakdown (incl. Linux-on-SH4 feasibility): `docs/os-options.md`
- see docs/networking-unlock.md — the lose-nothing live-access path (telnet/ftp already in ROM)
- **Extend stock:** keep JVC's CE image, patch modules (clock, splash), add
  your own `.exe`s, reskin the UI. Lower effort, lower risk.
- **Boot-to-your-own:** repoint the nav launch path (or repack the image) to
  start `explorer.exe` / Total Commander / your own shell — turn it into a
  general-purpose CE box. Bigger, more "fully owned," riskier.

**My recommendation: both, in sequence.** Extend stock first (safe wins), then
add a "boot to my shell" mode once the safety net (and ideally D3) is in place.

## D5 — Standalone, or networked + Pi co-processor?
The single biggest capability unlock is **wired networking**: an **AX88772
USB-Ethernet** adapter has a real SH-4 CE 5.0 driver, which lights up the
unit's built-in **telnet / FTP / HTTP** servers. Add a **Pi** as a co-processor
and the combos get wild (Pi bridges WiFi/OBD/SDR to the JVC; or the JVC becomes
a display for the Pi via the composite camera input).

**My recommendation: networked, with a Pi.** You already own the Pis. This is
where the project stops being "a hacked radio" and becomes "a networked SH-4
node in your lab."

---

# TIER 1 — Build tracks

Numbered by suggested order (safety first). Each becomes its own doc + scripts
as we execute.

### T1 — Safety net (do this before ANY reflash)
- Keep the pristine `1.0.024.1300` package untouched (already archived).
- Build + verify the checksum repacker on a **no-op repack** (repack with zero
  changes, confirm byte-identical / checksum matches) before any real patch.
- Prove we can **launch our own binary** (rename Total Commander CE **SH4** to
  the nav path, or add a registry launch entry) *before* baking anything into a
  reflash. Test as SD-launched software first, reflash last.
- If D3 = open: establish the UART console + NAND backup first of all.

### T2 — Networking bring-up (the force multiplier)
- Bind the **AX88772** USB-Ethernet SH-4 driver (drop the DLL + the
  `[HKLM\Comm\AX88772]` / `Group=NDIS` registry keys into the image).
- Reach the built-in `telnetd` (shell), `ftpd` (file transfer), `httplite`
  (status page). Now it's a headless-capable networked CE box.
- WiFi is a research project on SH-4 (no stock driver); **workaround:** feed the
  AX88772 into a tiny travel router or a Pi acting as an Ethernet→WiFi bridge.

### T3 — First SH-4 app + toolchain
- Stand up **CeGCC `sh4-mingw32ce`** (modern GCC, Docker) and/or eVC++ 4.0 SP4.
- First app: an **OBD-II / ELM327 digital gauge** (you own an ELM327) or a
  lab-metrics dashboard pulled over the AX88772 link. Exercises the toolchain
  we reuse for everything else.

### T4 — Boot splash + UI reskin (safe, high-reward, dark theme)
- Swap the boot splash bitmap in the image (safe; avoids the bootloader block).
- Reskin the entertainment UI via `imaging.dll` assets + registry edits
  (Tascal Regedit / Total Commander CE registry plugin on-device). Dark theme.

### T5 — Clock rollover patch  *(status: PAUSED — may be mooted by D1/D4)*
- The clock bug is a **GPS week-number rollover** in `NaviApp`. We can patch the
  week→date math in `.text` (stored raw → direct byte patch + checksum, no
  repack of compressed sections). RE is in progress; I paused it because if you
  pull the unit to the bench (D1=B) or replace the OS (D4), fixing the *stock*
  clock stops mattering. Say the word and I finish it.

### T6 — Media / codecs
- The SH7723 has **hardware H.264 decode/encode (D1@25fps)** + 2D/3D accel;
  MP3/WMA DMOs already present. Extend formats with CE DMOs or port **TCPMP**
  (classic CE player). Capped to SD-era resolutions + the 800×480 panel.

### T7 — OBD-II / gauges + CAN bench
- On-unit: the SH-4 ELM327 gauge app (T3). Pair with the ELM327 over COM/USB.
- Bench/vehicle-security: add a CAN interface (Pi + a CAN hat, or the Pico + a
  CAN transceiver) to sniff/replay frames and prototype telemetry tooling.

### T8 — RF / reception + SDR  *(your antenna question)*
- Stock tuner: a better/amplified antenna gives **modest** real gains — helps
  weak-FM and HD-Radio *lock* at the fringe, and cuts multipath. But FM is
  physics-limited (~line-of-sight); an antenna won't pull in distant stations
  dramatically. Worthwhile cheap wins: a proper amplified antenna + clean
  ground + an FM booster.
- The real "way more signals, way farther": **add an RTL-SDR** (on a Pi) — FM,
  AM, airband, weather, trunked, ADS-B, the whole spectrum, far beyond the car
  tuner. This is also squarely in your red-team RF wheelhouse.

### T9 — Retro gaming + the Dreamcast crossover
- **MorphGear** ships an **SH-4 CAB** → NES / SNES / Genesis / GB-GBC-GBA / SMS
  / Game Gear / TurboGrafx on the unit. 8-bit + most 16-bit are realistic at
  400 MHz (frameskip helps). The 800×480 touch panel makes a tidy little box.
- **Dreamcast angle:** the DC's CPU is a Hitachi **SH-4** — same ISA family as
  your SH7723. **KallistiOS** (open SH-4 homebrew SDK) means your disassembly
  and toolchain skills here transfer straight to Dreamcast homebrew/demoscene.

### T10 — Red-team / offensive (your own gear, legal)
- Best fit: a first-class **SH-4A Windows CE reverse-engineering target** —
  unsigned, unencrypted OEM code you can dump, disassemble, patch, re-checksum,
  reflash in a full edit→observe loop. Pure embedded/automotive RE muscle.
- Also: an always-on, <1.5 W networked CE **listener/relay** (telnet/ftp/http +
  a small SH-4 agent you write); a serial/COM-to-TCP bridge; a CAN/OBD vehicle-
  security bench. Honest caveat: no modern TLS and a 400 MHz SH-4 make it a poor
  general "drop box" vs. a Pi Zero — its value is as a *research target* and
  *lab node*, not a stealth implant.

### T11 — Pi integration (the force multipliers)
- **JVC screen as a Pi display:** the unit has a **composite camera input**. A
  Pi (composite out) → camera-in → the JVC shows the Pi's screen when the input
  is active. Pi 4 could even run **OpenAuto/Crankshaft (Android Auto)** and
  display it through the JVC. (Needs the reverse-trigger/input logic handled; a
  real experiment, big payoff.)
- **OBD bridge:** Pi reads your **BT ELM327** → serves data → JVC shows gauges
  over Ethernet (the CE BT stack is HFP-only, so the Pi is the clean bridge).
- **Network/WiFi bridge, SDR host, CAN interface** — Pi/Pico roles per track.

---

# TIER 2 — Fine tweaks (the yes/no stuff)

Custom splash art you design • UI color themes (dark) • custom boot sound •
EQ / time-alignment presets beyond the stock menu • custom POI layers (the
"Street Director Assistant" SD path) • backup-camera overlay customization •
steering-wheel-control re-map (your installed SWC kit works but is finicky —
remapping lives partly in the external SWC interface box and partly in the
unit's input handler, which we can disassemble) • boot-time demoscene art •
hidden/service-menu unlocks • map-data refresh (newer NAVTEQ where format
matches).

---

# Appendix A — Bill of Materials

Prices approximate (USD). "Chipset matters" items: buy the exact chipset noted.

| Item | Why / track | Where | ~Price |
|---|---|---|---|
| **USB-Ethernet, ASIX AX88772 / AX88772A** | T2 networking (the ONE confirmed SH-4 driver) | Amazon/AliExpress — Plugable USB2-E100, UGREEN AX88772, TRENDnet TU2-ET100; the "Nintendo Switch/Wii-U 10/100" ones are this chip | $10–15 |
| Powered USB hub (2.0) | run Ethernet + storage + OBD at once on one USB host | Amazon/AliExpress | $10–15 |
| **RTL-SDR Blog V4 + antenna kit** | T8 full-spectrum RX (on a Pi) | rtl-sdr.com, Amazon | $35–45 |
| USB ELM327 (optional) | T7 on-unit OBD (you have a BT one for the Pi path) | Amazon/AliExpress | $10–20 |
| Spare JVC 16-pin wire harness pigtail | T1/bench power + reinstall | Amazon ("JVC wire harness"), local car-audio | $7–10 |
| Inline fuse holder + 10 A fuses, spade/ring terminals | bench 12 V feed | Amazon/local auto | $8 |
| Small 4Ω speaker or powered monitors (off pre-outs) | hear audio on the bench | have / local | $0–20 |
| Active GPS antenna (Fakra/SMA) — optional | bench GPS lock | Amazon/AliExpress | $8–12 |
| Amplified FM/AM antenna or FM booster — optional | T8 modest reception gain | Amazon/local | $15–25 |
| M6 rack screws + cage nuts | 10" rack mount | Amazon/local | $8 |
| 3D-printed rack tray/faceplate | 10" rack mount (I'll design it — you print) | your printers | filament |
| **If D3 = open:** USB-TTL serial adapter, 3.3 V (CP2102/FT232) | UART console / unbrick net | Amazon/AliExpress | $8 |

Already on hand (no need to buy): BT ELM327; Pi 4, Pi Zero, Pi Zero 2 W,
(likely) Pico; bench DC power supply; oscilloscope; 10" rack; 3D printers.

---

# Appendix B — Other radios you can fully own (buy cheap)

> **Full, certainty-rated buying guide: `docs/ownable-radios.md`** (covers
> Alpine / Clarion / Orion / JVC / Kenwood / Pioneer by name). Summary below.

If you want a modern daily driver and/or a spare to brick fearlessly, the cheap
Chinese Android double-DINs are the surest "own it completely":

- **Unisoc UIS7862 (FYT-based)** — the current mainstream SoC; a **universal
  root** exists and the scene is active on XDA's Android Head Units forum and
  4PDA. Root = sideload anything, debloat, custom tweaks. New ~$100–200.
- **Rockchip PX6 (RK3399) / PX5 (RK3368) / PX30** "MTCx / Tesla-style" units —
  the classic modding platform with mature custom ROMs (Hal9k, Malaysk) and
  well-documented root; the vertical "Tesla-style" screens suit trucks. Often
  cheap used on Facebook Marketplace when people upgrade.
- Also rootable: **SC9853i** (Joying, x86; "Joying RootAssistant"), MTK
  **AC8227L** (cheapest, a bit more locked).

Reality check: "owning" Android = root + sideload + (often) custom ROM — very
achievable, but these are app-boxes with *more*-locked firmware than your JVC.
For the *same* deep, no-crypto firmware ownership as the JVC, the comparable
targets are other **Windows CE** head units (Kenwood DNX/DDX, older JVC KW
siblings) and CE PNDs — same freedom, same brick risk.

**Pick for the truck:** a used **PX6** or a **UIS7862** unit — modern daily
driver, fully rootable, cheap — which frees the JVC for the bench.

Communities/links in Sources below.

---

# Appendix C — Pulling it out + bench power wiring

**Removing it from the truck:** yes — you just **unplug the connectors at the
back of the radio** (main power/speaker harness, FM/AM antenna, GPS antenna,
USB, mic, A/V-in/camera, parking/reverse/illumination leads). **Leave the
truck-side harness in the dash** — the Ford→aftermarket adapter and the in-dash
wiring stay put; you don't pull anything on the vehicle side. Reinstall = plug
back in. (If you later fit a different radio, only the radio-specific pigtail
changes; the Ford adapter stays.)

**Powering it on the bench (from your DC supply):** the unit wants
- **Constant 12 V** (yellow / BATT) and **Switched 12 V** (red / ACC) — on the
  bench, **jumper these together** to +12 V,
- **Ground** (black) to supply −,
- **Parking-brake** lead → **ground** (enables video/nav on the bench),
- Illumination optional.
Put a **10 A inline fuse** on the +12 V. Idle draw is a couple of amps; audio
peaks can hit ~10 A, so keep volume modest if your PSU is small. A **spare JVC
harness pigtail** gives you labeled wire ends to clip onto — worth the $8.
Audio out: a small speaker on a speaker pair, or the **pre-out RCAs** to powered
monitors.

**Rack mount:** I'll design a 3D-printed 10" rack tray/faceplate to your rack's
dimensions so it sits next to the scope and PSU.

---

# Appendix D — Opening the case: reasons for & against

You said you'd reconsider with good reasons. Here they are, honestly:

**Reasons FOR (strongest first):**
1. **A real unbrick path.** A UART serial console + NAND access = you can
   recover from a bad flash. This single thing removes the project's biggest
   risk and lets you go aggressive (even full OS replacement) without fear.
2. **A full raw-NAND backup** — the ultimate preservation archive (beyond the
   firmware package), and a perfect byte-for-byte restore image.
3. **Internal mods** — add an internal USB WiFi/BT module, tap extra I/O/serial,
   power mods.
4. Confirm/annotate hardware (RAM/NAND sizes, debug pads) for the archive.

**Reasons AGAINST:** physical-damage risk; it's working now; your standing
preference to keep it shut; and it's simply **not needed** for software/SD work.

**Recommendation:** open it **only if it becomes a bench unit** (D1=B / D2=buy a
daily driver). On the bench, the recovery net is worth far more than the sealed-
case rule. If it stays your daily driver, keep it shut.

---

# Appendix E — Your hardware, and how each piece slots in

- **BT ELM327** → Pi reads OBD over Bluetooth, bridges to the JVC (CE BT is
  HFP-only, so the Pi is the clean path). Or use a USB ELM327 directly on-unit.
- **Pi 4** → the heavy co-processor: OpenAuto/Crankshaft (Android Auto) out to
  the JVC's composite input; SDR host; OBD bridge; network gateway.
- **Pi Zero / Zero 2 W** → tiny always-on helper: Ethernet↔WiFi bridge for the
  JVC, light SDR host, headless agent.
- **Pico** → microcontroller glue: CAN transceiver front-end, SWC button
  injection, bench power sequencing/watchdog, custom button panel.

---

# Appendix F — Brick-avoidance protocol (the rules)

1. Never touch the **bootloader block**. CE-image (NK), app, and map changes are
   recoverable-ish; a bad bootloader flash without a UART = permanent brick.
2. Keep the pristine `1.0.024.1300` package forever; mirror aging vendor links.
3. Validate the checksum repacker on a **no-op repack** before any real change.
4. Test every change as **SD-launched software** before baking it into a flash.
5. Prefer the unbrick net (Appendix D) before anything aggressive.

---

# Appendix G — Decisions log (living)

**Decided:**
- Archive/track everything in this repo (ongoing).
- **Guiding principle (user, Dec 12): LOSE NOTHING — additive & reversible only.** Preserve everything that already works; never regress it. The pristine 1.0.024.1300 package stays archived + checksum-verified (restore anytime); every change layers on top and improves. Nothing touches the boot block without a hardware recovery net.
- Boot splash: keep BOTH finished cuts (hacker cut + terminal/scanner/gadget/rain/link/LCARS) and rotate between them each startup. Plus a cinematic intro option. Assets in assets/splash/anim/.
- Mesh/"link all my machines" track — **dropped** for now (user, Dec 11).
- Open to pulling the unit to a **bench** + 10" rack mount, and to **opening the
  case** given good reasons (user, Dec 11).
- Clock patch — **UN-paused; approved (A1)** — fix via in-place code patch.
- **2026-12-12 teardown + triage (major):**
  - Face opened; full hardware map done (SH7723/R8A77234 + SST NANDrive + 2× hynix DDR + Fujitsu MB85R256 FeRAM, board LVA10934; body = power + SAF7741/M16C audio-tuner + Kyocera GPS; single front USB).
  - **UART ruled out** — no broken-out console; can't tap the inter-board connector while the face is mated to boot.
  - **Network RE'd + ACTIVE (not parked)** — usbhost.dll is a custom TX46036 OEM host using a detect-callback scheme, not MS LoadClients, so the stock ASIX driver can't drop in. Rather than rule it out, the host model was reverse-engineered: clients import only coredll + AstLogApi; the Detect ABI is `HANDLE Detect(ctx)`; in-ROM templates exist (USBDISK/usbaudio/usbHid for the USB client, **Ne2000test.dll** for the NDIS miniport); debug is solved in-ROM via the **ASTLog** framework. A from-scratch driver is now scaffolded in `drivers/ax88772-tx46036/`. Only blocker: a CE5 SH-4 cross-toolchain on a dev box. Full writeup: `analysis/network-driver-re.md`.
  - **Path = SD-flash features now; network driver in parallel (needs dev-box toolchain).** Approved feature set + sequence in "APPROVED BUILD PLAN" above.
  - AX88772B SH-4 WinCE driver obtained + verified (SH4 / CE-GUI PE), archived at `drivers/ax88772b-wince50-sh4/` — the NDIS + chip back-end reference for the new driver.

**Open (need your call):** none blocking.

**Won't do (this round):** dark map style (B3), custom fonts (B5), time-format defaults (A2/A3), config defaults (D1/D2/D4/D5), state dumps (E2/E3), and the "bonus" idea list — all declined in the Dec-12 triage. (USB networking is NO LONGER on this list — it's active; see above.)

---

# Sources

- KW-NT3HDT CE hacking recon — XDA (davidew98): https://xdaforums.com/t/q-windows-ce-5-0-for-automotive-hacking.1114425/
- SH-4 CE toolchain (CeGCC sh4-mingw32ce): https://github.com/palian-tech/cegcc-build
- dumprom (itsme/WJH): https://itsme.home.xs4all.nl/projects/xda/dumprom.html
- Total Commander CE (SH4 build): https://www.ghisler.com/wince2x.htm
- MorphGear (SH4 CAB): https://www.hpcfactor.com/scl/1042/MorphGear/MorphGear/version_2.1
- KallistiOS (Dreamcast SH-4 SDK): https://github.com/KallistiOS/KallistiOS
- UIS7862 rooting guide: https://shidevil.github.io/tutorial/Rooting-UIS7862-Android-Car-Headunit
- Android Head Units forum (XDA): https://forum.xda-developers.com/f/android-head-units.4267/
- PX5/PX6/PX30 custom ROM (Hal9k): https://forum.xda-developers.com/t/rom-px5-px6-px30-q-10-hal9k-mod-v5-for-mtcx-hctx-head-units-with-android-10-9-8-6.4314163/
- AX88772 USB-Ethernet (example): Plugable USB2-E100 — https://www.bhphotovideo.com/c/product/1726903-REG/plugable_usb2_e100_usb_2_0_to_10_100.html
- RTL-SDR: https://www.rtl-sdr.com/
- OpenAuto/Crankshaft (Pi Android Auto): https://github.com/opencardev/crankshaft

---
# APPROVED BUILD PLAN — 2026-12-12 (triaged with user; authoritative)

Supersedes the UART+network roadmap (kept below as history). Markers: ⚡ quick/low-risk · 🔧 needs disasm or a small tool · 🧱 blocked.

## Findings that reshaped the plan (Dec-12 teardown + RE)
- Face opened; full map: the nav computer is in the FACE — **SH7723 (R8A77234)**, **SST NANDrive** (OS), **2× hynix DDR** (~128 MB), **Fujitsu MB85R256 FeRAM** (serial/run-time/config), board **LVA10934**. Body = power board + **NXP SAF7741 / Renesas M16C** audio-tuner + **Kyocera ELP-401** GPS. **Single front USB** (host/mass-storage).
- **UART ruled out** — no broken-out console on any board; the console (if any) rides the inter-board connector, which can't be tapped while the face is mated to the body to boot. No live serial.
- **Network ACTIVE (RE'd, being built)** — `usbhost.dll` is a custom **TX46036 OEM host** using a detect-callback scheme (`Detect\{Dll,Entry}`), **not** Microsoft `LoadClients`, so the stock ASIX `ax88772b.dll` won't drop in. The host model is now reverse-engineered and a from-scratch driver is scaffolded in `drivers/ax88772-tx46036/` (detect-callback front-end + NDIS back-end modeled on in-ROM `Ne2000test.dll`; ASTLog for debug). Only blocker = a CE5 SH-4 cross-toolchain on a dev box. See `analysis/network-driver-re.md`.
- **The SD-flash features below proceed in parallel** — patch code in place, swap files, edit config/hive; integrity is a 1-byte sum; the stock package is a one-flash rollback.

## Approved features (user triage)
A1 clock fix · B1 dark theme · B2 animated boot splash (ours to design) · B4 cursor icons (dino/spaceship/witch-broom, slick-realistic) · B6 UI text/branding/easter eggs · C1 speed-cam warner unlock · C2 service menu · C3 kill nags · C4 safe limits only · C5 boot-into-last-mode · C6 video-in-motion · C7 custom apps · D3 voices · E1 full on-device backup · E4 SD data import · F1 POIs · F2 TMC list · F3 nav defaults · **retro gaming (headline C7)**.

## Build order (foundational/reversible first)

**Phase F — Foundation (no device risk)**
- ⚡ Verify a known-good STOCK restore card (rollback baseline). [H1]
- ⚡ Build + verify the SD patch/repack pipeline (patch → fix SumList → package); dry-run on one trivial change. [H3]
- ⚡ Everything staged/versioned in repo; one change per flash. [H4]

**Phase 1 — Clock fix (proves the pipeline) [A1] 🔧**
- Locate the GPS week→date math in NaviApp/DPPathfinder (SH-4A disasm), in-place code patch, re-checksum, flash.

**Phase 2 — Appearance [B1 B2 B4 B6] ⚡**
- Dark theme (Theme.skn / Resource.skn / MainSkin.skn + PNGs).
- Animated boot intro (our design).
- Cursor icons: dinosaur, spaceship, witch's broom (slick/realistic, heading-rotated) alongside stock jet + car.
- UI text / branding / easter eggs (Lang_*.skn).

**Phase 3 — Feature unlocks (code patches) [C1 C2 C3 C5 C6 C4] 🔧**
- Speed-camera warner region-lock off [C1]; expose service/hidden menu [C2]; kill disclaimers/nags [C3]; boot into last mode [C5]; verify + patch any video-in-motion gate [C6]; safe limit removals only, flag hardware-risky ones (e.g. volume cap) for per-item OK [C4].

**Phase 4 — Content & data [D3 F1 F2 F3 E4]**
- 🔧 Voices: audit the TTI TTS engine; add/replace prompts & voices as feasible [D3].
- ⚡ Custom POIs [F1]; TMC station list [F2]; routing/nav defaults [F3]; SD data import [E4].

**Phase 5 — Custom apps (C7) + backup tool + RETRO GAMING 🔧**
- C7 framework: compile first SH-4 CE app (cegcc), wire a launch point (menu / button / "boot into games"). First proof: diagnostics screen or a simple game.
- On-device BACKUP/DUMP tool → write filesystem + FeRAM to SD/USB = full unit backup [E1]. (Stock card covers OS rollback until this exists.)
- RETRO GAMING (headline): port a lightweight emulator (NES / GB / SMS; Genesis = stretch) to WinCE SH-4A via cegcc. Input: USB keyboard via existing `usbHid.dll` (verify gamepad) or on-screen touch; ROMs off SD/USB. SNES / N64 / PSX = out.

## Parked / declined (this round)
🔧 **Wired USB networking — ACTIVE, not parked.** RE complete; driver scaffolded in `drivers/ax88772-tx46036/`; blocked only on a dev-box SH-4 CE toolchain (see `analysis/network-driver-re.md`). WiFi still via a downstream bridge/Pi once wired is up. Declined: dark map [B3], fonts [B5], time-format defaults [A2/A3], config defaults [D1/D2/D4/D5], state-dump [E2/E3], the "bonus" idea list.

---

# BUILD ROADMAP (what to add/change) — logged 2026-12-12  — **[SUPERSEDED 2026-12-12: assumed a UART console + AX88772 LoadClients networking; the Dec-12 teardown ruled out both. Kept for history; see APPROVED BUILD PLAN above.]**

Governing rule throughout: lose nothing, every change reversible. Phases are
ordered by dependency + risk (reversible/live first, flash last).

## Phase 0 — Foundation (one bench session; gate for everything)
- UART in (FTDI, try 38400 8N1) → serial shell.
- FULL verified backup over that shell: whole filesystem + 3 hives + all
  .ini/.skn + stock update ZIP. This is the rollback net.
- Install AX88772 driver (AX88772.dll + one LoadClients reg key) → reboot →
  telnet/FTP over Ethernet (already enabled, no auth). From here everything is
  live + network-based.

## Phase 1 — First wins (live over network, instantly reversible)
1. CLOCK FIX (start here) — the original itch; build a set-time-at-boot helper
   (cegcc homebrew + Launch key) / live-test the date path. Additive, reversible,
   and it stands up the homebrew pipeline we need for everything else.
2. Illumination colors — edit the 8 RGB presets in SysmanConfig.ini.
3. AV tweaks — raise volume ceiling, rear-cam/1Seg/sat toggles in EntConfig.ini.
4. Homebrew toolchain — stand up cegcc sh4-mingw32ce; compile + drop first .exe.
5. On-device tools — file manager / registry editor / terminal for direct control.

## Phase 2 — Bigger adds (mostly live, low risk)
- WiFi (RT3070) + mesh into the home lab for in-truck/remote access.
- OBD2 gauges — BT ELM327 → homebrew gauge/dash app on the screen.
- Media / retro — custom media features; DOOM/emulator if SH-4 CE allows.
- Steering-wheel controls / hands-free BT tuning.

## Phase 3 — Deep cuts (need a reflash → gated on recovery net + verified backup)
- Boot splash — RE the .skn format; put our custom boot animations on it.
- Dark UI reskin — custom theme via Resource.skn / Theme.skn.
- Bake-in — once clock patch + drivers are proven live, bake into a reflashed ROM
  so networking/clock survive permanently without the manual install.
