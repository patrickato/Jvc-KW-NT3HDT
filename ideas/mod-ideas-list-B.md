<!--
PROVENANCE: AI-generated brainstorm collected by the owner (Dec 2026). Sources include
Venice AI and other assistants. UNVERIFIED — kept for inspiration only. Some claims conflict
with this repo's confirmed findings (notably: this list says "ARM SoC" — it is actually
Renesas SuperH SH-4A, little-endian; and the integrity scheme is sum-mod-256 with NO
signatures). See ../ideas/README.md for the reality-check and
../ideas/consolidated-roadmap.md for the fact-checked, prioritized version.
-->

# Mod ideas — list B (AI brainstorm, unverified; 100-item ladder)

That's the unit — 2011-era JVC Arsenal, 6.1" 800x480 touchscreen, DVD/CD, SD slot, USB, HD Radio
with Total Traffic, Bluetooth, NAVTEQ nav on internal flash, 4V preouts, rear camera input.

The reason this one is genuinely hackable and not a sealed brick: it runs **Windows Embedded CE
5.0 on an ARM SoC**, and JVC shipped its firmware updates as a **FAT32 SD card with a zip you
extract onto it**. That means the update mechanism is a local, file-based installer that reads
removable media — no server, no signing chain in your way, no OTA handshake. If you can make the
unit read a file, you can make it run code.

*(Repo note: the SoC is SuperH SH-4A, not ARM. The "no signing chain" guess is correct — integrity
is a sum-of-bytes-mod-256 checksum.)*

Below is the full escalation ladder, mild to absurd. Two ground rules first: **pull a full NAND
dump and keep a known-good stock SD recovery set before you modify anything**, and **do your first
month on a bench harness with a 12V supply**, not in the dash.

---

## Tier 0 — Zero risk, no tools

1. **Ground the parking brake wire.** On this unit that's a master bypass — it unlocks DVD/video and lets you poke nav and Bluetooth settings in motion.
2. **Change the opening screen / splash** if the menu exposes it, and the wallpaper.
3. **Load a themed skin** on the nav and audio screens.
4. **Fill the SD with your own music, album art, and folder structure** — then get annoyed at the file browser and use that annoyance as motivation for Tier 2.
5. **Rename the source icons** by editing whatever label strings live on the card, if they're file-backed.
6. **Set the clock to 24h, metric, and your actual region** — small, but it's the first time you're changing persistent config.
7. **Exercise every input on the bench**: rear camera, A/V in, USB host, DVD, SD, HD Radio, BT pairing. Know the baseline before you break it.

## Tier 1 — File-system level, fully reversible

8. **Extract the official firmware zip (`NT3_HDT.zip`) and just read it.** File tree, CABs, DLLs, EXEs, scripts, config. This is the single most valuable afternoon you'll spend — you're mapping the machine.
9. **Identify the shell/launcher executable and what starts it** — the registry key or autorun file that names it. That's the door.
10. **Find the update manifest** and learn exactly which filenames the updater looks for, and in what order. Reproduce the sequence by hand.
11. **Hash-diff two firmware versions** to see what JVC actually changed, and whether any integrity check exists at all.
12. **Back up the entire internal flash to an SD card** if the unit exposes a copy/export path, and mirror it to your PC twice.
13. **Build a "cartridge" set of SD cards**: one stock recovery, one daily-driver, one experimental. Swap rather than overwrite.
14. **Add files the unit ignores** — text notes, a readme, your own folder — and confirm they survive a reboot. You now have writable persistent storage.
15. **Drop a `.reg` file and a CE registry import tool** on the card and see if it applies. Registry access is the keys to the kingdom.
16. **Install a CE file manager** (Total Commander CE, or something small you compile) and browse the actual internal tree, including `\Program Files`, `\Windows`, and the startup folder.
17. **Add a task manager** and watch what processes are running and what they're called.
18. **Swap in an alternative media player** with real codec support (TCPMP, or a VLC CE build) and play formats the stock player chokes on.

## Tier 2 — Running your own code

19. **Write a trivial CE 5.0 ARM binary** in the platform builder / eVC4 toolchain and get it to launch. "Hello World" on the dash is the milestone. *(Repo note: target SuperH SH-4A, not ARM.)*
20. **Chain-load it**: have the stock shell start, then your app on top. Non-destructive, and you can still get back to the factory UI.
21. **Replace the shell outright** with a finger-friendly launcher built for CE 5.0 sat-nav units — ceFFM is the established one, and the XDA thread on CE 5.0 automotive hacking names this exact model.
22. **Build your own launcher** in C# or C++ with big tiles: your media, your nav, your gauges, your camera.
23. **Script the unit with MortScript** — timers, conditional launches, tap sequences, volume ramps.
24. **Custom boot logo** pulled from your own image, plus a startup chime you compose.
25. **Kill the nag screens** — the reverse-camera warning, the "drive safely" splash, the BT connect prompt.
26. **Auto-start your phone's tether on boot** so the unit comes up already online.
27. **Auto-resume playback** at last track and volume on ignition, so it picks up where you left off.
28. **Remap the physical buttons** — SRC, AV MAP, the knob — to your apps instead of JVC's.
29. **Replace the nav app entirely** with iGO Primo for WinCE: custom skins, TTS voices, your own POI set, way better routing than 2011 NAVTEQ.
30. **Strip the HD Radio tuner's metadata** (artist/title/album art) out of the data stream and draw it into your own now-playing screen.
31. **Build a "now playing" page** that pulls from your phone's player over the tether instead of the head unit's own.
32. **Custom reverse-camera overlay** — guidelines you actually like, plus a caption bar.
33. **Run a stats keeper**: hours powered, top volume, distance, trips. Display it on an about screen.
34. **Write a logging build** that dumps every button press and touch coordinate to a text file for later analysis.

## Tier 3 — Firmware surgery

35. **Repack a firmware image with your launcher baked in** so a bare SD restores a unit that already boots into your UI.
36. **Rebuild the CABs** and reinstall them, watching for checksum failures — learn exactly how much integrity checking exists.
37. **Patch the JVC app's own strings** — rename "AV MAP" to whatever you want, change menu wording, fix the terrible address matching.
38. **Bypass the speed lockout in the app layer**, not just at the wire, so every setting is editable in motion.
39. **Raise the internal volume/limiter ceiling** in config.
40. **Enable features the NT3HD has that the NT3HDT ships disabled**, and vice versa — they're the same board.
41. **Delete the Total Traffic and other dead services** whose servers no longer exist, and stop them from booting.
42. **Add a fake "demo mode"** that plays a canned attract loop for car shows.
43. **Make the unit boot into a fake BSOD, wait four seconds, then "repair" itself** and come up normal.
44. **Write a panic partition** — hidden second SD image that restores stock in one insert, so you can be reckless.
45. **Run a local web server on the unit** and control it from your phone's browser instead of touching the screen.

## Tier 4 — Hardware

46. **Find the debug UART.** Open the case, hunt the pads near the SoC, clip a USB-TTL adapter, and get a boot log. Everything after this gets easier.
47. **Dump the NAND properly** through the bootloader (EBOOT) rather than trusting the unit's own export.
48. **Build a bench harness**: 12V supply, speaker loads, the whole loom, a switch panel. Never flash in the car again.
49. **Emulate the unit under QEMU** so you can develop without risking hardware.
50. **Tap the panel's RGB/LVDS lines** and put an HDMI-to-RGB scaler on them, so the same 6.1" glass can show a Raspberry Pi. Switch sources with a relay.
51. **Do the reverse**: keep the JVC's brain, add a Pi purely as a rendering box feeding the A/V input.
52. **Tap I2S and feed the amp from a real DSP**, using the JVC as a display and preamp only.
53. **USB host peripherals** — keyboard, mouse, gamepad, flash drives, USB GPS, USB DVB-T stick, USB camera.
54. **USB Bluetooth ELM327 + a CE OBD app** for live gauges, codes, and datalogging on the dash screen.
55. **USB HID rotary encoder + buttons** for a proper physical volume/track knob.
56. **A microcontroller on the steering-wheel remote input** to encode arbitrary commands, or to log and remap the wheel buttons.
57. **RFID/NFC fob reader** so the unit only unlocks for you — a starter-kill feel without touching the car's wiring.
58. **CAN/OBD bridge with Home Assistant** — presence, "arrived home" triggers, garage door, lights.
59. **LTE modem + hotspot**, with the 50W amp as the speaker for the whole rig.
60. **Always-on GPS logger** with upload, plus SMS alerts if the car moves without you.
61. **Supercapacitor + shutdown controller** so cranking doesn't reboot it and it powers down cleanly.
62. **Tap the touchscreen digitizer with a Pi Pico** as a man-in-the-middle — log touches, inject ghost taps, build gestures JVC never imagined.
63. **A microphone + RTA display** so it doubles as a tuning tool for the system it's installed in.
64. **Use the HD Radio/FM tuner as a crude spectrum display.**
65. **Rear-seat screen on the video out**, DVD as the source, and a second wireless remote.
66. **Dashcam recording** off a USB capture device.
67. **Gut it**: keep the chassis, faceplate, panel, and amp; put a Pi 5 inside. A sleeper that looks completely stock.
68. **Build a boombox** — the unit, a battery, and two good drivers in a Pelican case.
69. **Suitcase nav** for a bike, boat, or hiking rig.
70. **Kitchen table nav unit** on a 12V brick, permanently on the bench, showing maps and weather.

## Tier 5 — Absurd

71. **Doom. Quake. Wolf3D. ScummVM. MAME.** CE ports exist for all of them and the panel is 800x480.
72. **NES/SNES emulator** with a USB pad, for the passenger.
73. **Boot into a text console** and do the whole thing CLI-only for a month as an exercise.
74. **Make it talk** — TTS announcements for arrival, fuel, weather, or insults.
75. **Voice control** via local STT offloaded to your phone over the tether.
76. **Stream music videos from a Samba/NFS share.**
77. **Rip CDs to SD with the DVD drive** and build a library.
78. **The unit gets a name and a personality** — greetings on unlock, comments on your driving.
79. **Custom generative visuals** on the screen while parked at a show.
80. **A small camera on the mirror** feeding the A/V input as a "rear view mirror cam."
81. **Compose and install your own startup chime**, then a second one for shutdown.
82. **Boot animation**: your own logo sequence, 10 seconds, with sound.
83. **A 6.1" photo frame mode** for parked display.
84. **Sell pre-modded units** with your image already flashed.
85. **Document all of it** in a public thread — this model has almost no writeup and the next owner will thank you.
86. **Fully automate the bench**: relay-switched power cycling, scripted flash-and-test loops overnight.
87. **Make the whole car boot sequence a bit**: ignition, chime, boot animation, greeting, gauges, then nav.
88. **Install a hidden "party trick" build** that only activates with a specific button combo, so the daily build stays sane.
89. **Run it as a home-assistant dashboard** in a wall panel when it's not in the car.
90. **Put a Pi in the trunk running a full desktop**, and reduce the JVC to a thin client for it.
91. **Write your own nav from scratch** against a local OSM tile server.
92. **A "time capsule" build**: boot straight into 2011-era UI, firmware, and services, deliberately.
93. **Wire it to a shopping cart** and make a portable demo car.
94. **Have it read the OBD data aloud in a robot voice** while you drive.
95. **Give it a screensaver of your own face.**
96. **Make the boot logo your face.**
97. **Make the reverse camera show your face.**
98. **Turn the SD slot into a cartridge system** where each card is a different personality, genre, or era of the unit.
99. **Have it display a countdown to a date** on the home screen, then the payoff.
100. **Wire in a small thermal printer** and print trip receipts.

---

Start at 8 and 46 — reading the firmware and finding the UART — and the rest of the ladder opens itself.
