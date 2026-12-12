# OS options for the owned KW-NT3HDT (SH7723 / SH-4A)

The full menu, least-radical to most, with honest effort/risk. This is the fork
that decides where modding energy goes: **make the stock OS yours**, or **put
your own OS on it**.

## The one thing that governs every option: drivers

The CPU being open (no crypto, repack solved) is *not* the hard part. The hard
part is **peripheral drivers**. The stock CE image already drives this exact
board's: LCD controller (800×480), **resistive touch**, SD + NAND, audio + amp,
**HD Radio tuner/DSP**, GPS serial, and the vehicle I/O (reverse, parking, SWC).
JVC wrote those; they are not public. Any OS you bring has to drive the same
hardware — some of it has upstream support, some would need reverse-engineering.

And one hard gate: **replacing the boot chain with no UART recovery = permanent
brick.** So every "new OS" option below is gated on opening the unit first (the
teardown you already green-lit) to get a serial console / unbrick path.

---

## Tier 0 — Patch & extend stock CE 5.0  *(current path — recommended baseline)*
Keep JVC's image; patch modules (clock, splash), add your own SH-4 CE apps,
reskin the UI. Everything already works because JVC's drivers stay in place.
- **Effort:** low. **Risk:** low (NK/app changes are recoverable-ish; never touch
  the boot block). We already have the crack + repack/checksum tool + SH-4
  disassembly.
- **Ceiling:** it's still CE 5.0 on SH-4 — dated, no modern web, and most CE
  homebrew needs recompiling for SH-4.
- **Verdict:** this is where ~90% of the fun/value lives at near-zero risk.

## Tier 1 — Own the userland: boot to your own shell  *(recommended "make it mine")*
Keep JVC's kernel + drivers, but repack the NK image so it launches **your**
shell/app instead of the nav app (`explorer.exe`, Total Commander CE, or your own
SH-4 program). The unit becomes a general-purpose CE box that still has full
hardware support (display/touch/audio/SD all work).
- **Effort:** low–medium. **Risk:** low. (Note: this unit has *no* stock SD
  autorun — recon found it absent from the hives — so the route is repacking the
  image/registry launch entry, which we can do.)
- **Verdict:** the sweet spot for "it's mine." You replace the face and the apps
  without opening the driver can of worms. Pair with Tier 0.

## Tier 2 — Build your own Windows CE image (Platform Builder)
Use Platform Builder 5.0 to roll a custom CE 5.0/6.0 image — **but you need a BSP
(board-support package) with drivers for this board.** JVC's BSP isn't public;
you'd adapt a generic SH7723 BSP and re-write the JVC-specific drivers (tuner,
amp, touch). Huge work for a marginally newer CE.
- **Effort:** very high. **Risk:** high (custom kernel + boot).
- **Verdict:** rarely worth it vs. Tier 1. Skip unless you specifically want CE
  BSP experience.

## Tier 3 — Replace CE with Linux (sh4)  *(the moonshot — more feasible than you'd think)*
The real surprise from checking current reality:

- **sh4 is still a mainline Linux architecture** (arch/sh) and still builds
  (Buildroot tests sh4a continuously), though it's **minimally maintained** — a
  "dusty corner" kept alive by a few hobbyists (Debian's sh4 port + kernel SH
  maintenance is largely one person). There's open talk that niche arches like
  this may drift toward the BSDs. Specific old board files are being pruned.
- **The display controller for our exact chip has a mainline driver.** The
  SH-Mobile LCDC framebuffer driver (`sh_mobile_lcdcfb`) was written for this
  silicon and is literally *"tested on sh7723 and sh7722."* That means the
  screen can work under Linux.
- Companion SH-Mobile drivers from the same era exist upstream too: `sh-sci`
  (serial → GPS is then trivial), `sh_mobile_sdhi`/`sh_mmcif` (SD), and FSI/
  SH-Mobile audio. So **display + SD + serial + sound are plausible.**

The walls:
1. **Bootloader.** You'd need U-Boot (or a loader) on the NAND to start Linux.
   U-Boot's SH port exists but is **ancient and barely maintained** (its docs
   are frozen at 2008; SH boards are being removed; even experts report trouble
   writing a new U-Boot to flash). Getting a loader on without bricking is why
   **the UART console comes first.**
2. **The JVC-specific peripherals.** HD Radio tuner/DSP, the amp, and the exact
   **touch controller** have no Linux drivers — you'd reverse-engineer them or
   do without (e.g., lose the radio tuner until RE'd).
3. **Era mismatch.** SH-Mobile's richest Linux support was the ~2.6.3x–3.x days
   (pre-device-tree, board-file based). You'd likely pin to an older kernel or
   carry a custom board port forward.
- **Effort:** very high (a real retro-porting project). **Risk:** high (bootloader).
- **Verdict:** a legitimate, genuinely cool moonshot — display/SD/serial/audio
  are within reach thanks to the sh7723-era SH-Mobile drivers — but it's gated on
  (a) opening the unit for a recovery net, (b) accepting you may lose tuner/amp
  until reverse-engineered, and (c) a lot of work on a fading upstream. Treat it
  as the long-term bench goal, not the next step.

## Tier 3b — NetBSD (alternative Unix)
NetBSD historically has SH ports (Dreamcast = SH-4; `hpcsh` = SH-3 CE handhelds),
and the BSDs are where some SH users are expected to land as Linux support fades.
Same driver walls as Tier 3; worth a look if you go the Unix route. (Verify
current NetBSD/sh status before committing.)

## Tier 4 — Bare metal / your own tiny kernel  *(fun, single-purpose)*
Write bare-metal SH-4 code — no OS — driving the board's LCDC/etc. yourself
(Dreamcast-homebrew style; the CPU/toolchain knowledge from KallistiOS transfers,
the peripherals don't). Great for a dedicated gauge display or a demoscene device;
not a general-purpose OS.
- **Effort:** high. **Risk:** medium (still a boot/flash concern).
- **Verdict:** a blast for a single-purpose build; not how you'd run "a computer."

---

## Recommendation / sequence
1. **Now:** Tier 0 + Tier 1 — own and extend stock CE, boot to your own shell.
   Highest value, lowest risk, uses what we've already built. Fix the clock, swap
   the splash, reskin, add homebrew + networking.
2. **After opening it (UART recovery net):** the door opens to Tier 3. Dump the
   NAND first (full backup), stand up the SH-4 toolchain, and start with a Linux
   framebuffer bring-up (display + SD + serial) as a bench experiment — flash
   nothing to the boot block until the console can recover it.
3. **Linux as the moonshot**, not the daily plan. If it lands, *that's* "fully
   owned." If the tuner/amp RE proves too deep, stock CE (Tier 0/1) remains the
   everyday build.

## Brick-risk ladder (lowest → highest)
app/resource swap on stock CE  →  NK image repack (Tier 1)  →  custom CE image
(Tier 2)  →  installing U-Boot + Linux (Tier 3).  The line you don't cross
without a UART recovery net is the **boot block**.

## Sources
- SH-Mobile LCDC driver "tested on sh7723/sh7722": https://lab.nexedi.com/kirr/linux/-/commit/cfb4f5d1750e05f43902197713c50c29e7dfbc99
- Kernel sh feature status: https://docs.kernel.org/arch/sh/features.html
- "Future of 32-bit support" (SH a fading MMU port; BSD drift): https://lwn.net/Articles/1036280/
- Buildroot still tests sh4a: https://lwn.net/Articles/648458/
- U-Boot SuperH (frozen docs, SH4 core): https://docs.u-boot.org/en/latest/arch/sh.html
- U-Boot SH board removals / flashing trouble: https://lists.denx.de/pipermail/u-boot/2023-November/536227.html
