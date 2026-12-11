<!--
PROVENANCE: AI-generated brainstorm collected by the owner (Dec 2026). Sources include
Venice AI and other assistants. UNVERIFIED — kept for inspiration only. Some claims conflict
with this repo's confirmed findings (e.g. CPU is SuperH SH-4A, not ARM; integrity is
sum-mod-256 with NO signatures). See ../ideas/README.md for the reality-check and
../ideas/consolidated-roadmap.md for the fact-checked, prioritized version.
-->

# Mod ideas — list A (AI brainstorm, unverified)

Good news: you picked one of the better candidates for this. That unit runs **Windows CE 5.0**
on the nav side, and the firmware ships as a plain extractable update package delivered via SD
card — people were already digging through the ROM on XDA a decade ago. So your instinct is
right, the door is open. What you actually get is binaries and file system access, not source,
but for WinCE that's a lot more than it sounds.

Before the list, three things worth internalizing:

**The real assets here aren't the software.** It's the 6.1" 800x480 TFT, the resistive touch
panel, the AV input, six preouts, and the built-in GPS receiver. WinCE 5 is ancient, slow, and
hostile. The best mods treat the unit as a *display and a source*, not as a computer to be
modernized.

**Brick risk is real and asymmetric.** The SD update path is likely your only recovery route. If
you corrupt the boot area you're into JTAG or a flash clip. Keep an untouched copy of the stock
firmware archive, and verify whether the updater checks signatures before you start swapping
binaries.

**Bench it properly.** 12V, 10A supply, not a wall wart. Ground the parking brake wire so video
runs without the brake on. The detachable faceplate is a gift here — the SD slot lives in the
panel, so it's all reachable on the bench.

Also useful to know: your firmware revision displays when you reattach the panel after an update
attempt, so you can confirm what's actually flashed.

---

## Mild — cosmetic and configuration

1. Flash the latest stock firmware first, so you have a known-good baseline and the newest binary set to diff against.
2. Dump the update archive and unpack it. See what's loose files, what's packed, what's signed. This tells you the whole shape of the project.
3. Replace the boot splash and startup logo.
4. Custom startup sound.
5. UI skins and menu art swaps.
6. Load your own POI files — speed cameras, charging stations, whatever regional database you care about.
7. Add custom nav voice prompts, or record your own.
8. Kill the button beeps and the chime.
9. Registry edits for default volume, brightness curve, and auto-dimming behavior.
10. Parking-brake bypass so video plays in motion.
11. Unlock region-disabled features (dual-zone, camera input, satellite radio add-on detection).
12. Retune the variable color illumination to something less garish.

## Moderate — actual software control

13. Drop a WinCE registry editor and Total Commander CE on the SD card and run them.
14. Once you have a shell and a registry editor, launching arbitrary WinCE EXEs is just a matter of a launcher entry.
15. Rip out the OEM nav and run **iGO Primo** or a TomTom WinCE build against OSM-derived maps. This is the single biggest quality-of-life upgrade available and it's well-trodden territory.
16. Better media players than the stock one — WinCE has dozens.
17. GPS track logging to SD.
18. OBD-II live data: cheap ELM327 over Bluetooth, plus a WinCE OBD app. Gauges and codes on the screen.
19. USB Wi-Fi dongle, if you can find one with a WinCE driver that matches the stack.
20. Tether to a phone hotspot for online traffic and streaming.
21. Rear camera plus a front camera and a manual switch box.
22. External DSP (miniDSP or similar) fed from the preouts, then tune properly.
23. Sub and amp install using the dedicated sub control.
24. HD Radio "Artist Experience" and RDS+ metadata, if the tuner chip supports it.

## Wild — hardware and OS

25. **Boot Linux from SD instead of WinCE.** Hard, dependent entirely on the SoC, and people have done it on comparable units. Identify the SoC first — that decides whether it's a weekend or a fantasy.
26. Repack the update image with modified binaries. Signature check determines whether this works at all.
27. **Feed the AV input from a Raspberry Pi or Android stick.** This is the killer mod. The head unit becomes a dumb display for a real computer, and you stop fighting WinCE entirely.
28. Then solve input: the touch panel is resistive, so tap its analog lines into an ADC and present the coordinates to the Pi as a USB HID device. Arduino plus a handful of resistors. Genuinely done before.
29. Tap the internal GPS module's UART and feed clean NMEA to the Pi. Free GPS for the CarPC.
30. Sniff the HD Radio chip's I2C/SPI lines — the tuner is an off-the-shelf Silicon Labs part.
31. Emulators: Doom, NES, ScummVM, MAME. The touchscreen is mediocre for it but it works.
32. Dashcam recording to SD off the video input.

## Unhinged

33. Swap the amp chip for something with more headroom.
34. Upgrade the power supply section and bulk capacitance.
35. Replace the resistive panel with a capacitive one and a USB touch controller.
36. JTAG or SPI-clip the flash and take a full dump, so you can restore from anything.
37. CAN bus sniffing on the vehicle side for steering wheel controls and illumination, if your car has them.
38. Convert it permanently into a bench display and test rig for the Pi.
39. Full teardown, chip identification, and a written hardware map for whoever comes after you — the community documentation for this specific model is thin, and that's the most valuable thing you could produce.

---

If I were doing it: firmware baseline and dump first, then registry and shell access, then the Pi
on the AV input with a touch-panel HID bridge. That path gives you 90% of the payoff without ever
gambling the bootloader.
