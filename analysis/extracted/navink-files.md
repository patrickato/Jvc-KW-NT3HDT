# NaviNk ROM — recovered file table (121 files)

Recovered 2026-12-12 by resolving the `FILESentry.lpszFileName` pointers
(va→file: `off = va - 0x881A0000 + 0x200`). Earlier these showed as `?`.

## High-value targets

**Registry hives** (this is the "compressed default registry" we couldn't read
before — it's a named ROM file, extractable + decompressable offline):
- `default.hv` (159744) — the ROM default registry. Holds `COMM\TELNETD` /
  `COMM\FTPD` `IsEnabled`, service launch order, USB LoadClients bindings, and
  likely time/GPS settings. **Next offline target.**
- `boot.hv` (28672), `user.hv` (28672)

**Config / init:**
- `SysInitSetting.ini` (1950), `SysmanConfig.ini` (1271) — startup / service mgr
- `initdb.ini` (7172), `initobj.dat` (35402), `EntConfig.ini` (558, entertainment)
- `NaviModelType.ini` (4), `SaveFilesList.ini`, `UserDataList.ini`

**UI layer (the whole look-and-feel — the mod surface):**
- `Resource.skn` (6828032), `Theme.skn` (1449984), `MainSkin.skn` (12288),
  `Font.skn` (13340672), `bitmap.skn`
- `Lang_*.skn` ×21 languages (English_US/UK, German, French, Russian, Arabic…)
- `horizon_3d_day.png` / `horizon_3d_night.png` (the 3D nav horizon), `POI*.png`,
  `RoadIcons*.png`, `SpecialBitmaps.png`, `stopover_flags.png`

**Map rendering:** `mapconfig_day_*` / `mapconfig_night_*` (×18 .mbf),
`roadicons.ri`, `*_City/Road_*.bf` map fonts (Latin/Cyrillic/Greek/Special),
`tahoma.ttf`, `poi_E.pc` / `poi_J.pc`, `TmcStationlist.dat` (TMC traffic).

**TTS / voice:** `TTI*.txt` ×13 locales, `tti.te`, `tti.png`.

**Misc:** `version.exe`, `wince.nls`, `imejpps.dic`, `ceconfig.h`, `cemgrc.exe`,
`celog.dll`, `tcpipc.dll`.

## Why it matters
- The **registry** being an extractable ROM file reopens the autostart/clock
  questions we'd parked as "read live" — we can read it offline now.
- The **.skn / .png UI files** are the entire basis for reskinning (dark theme,
  custom boot splash, custom UI) — editable without touching code.

## Full list (name / realsize)
```
ceconfig.h 9499
wince.nls 326350
initobj.dat 35402
boot.hv 28672
default.hv 159744
user.hv 28672
initdb.ini 7172
close.2bp 134 / ok.2bp 134 / stdsm.2bp 1030 / viewsm.2bp 838
stdsm.bmp 2038 / viewsm.bmp 1654
imejpps.dic 250976
tahoma.ttf 128844
netmui.dll 2560 / cemgrc.exe 14848 / cetlkitl.dll 7680 / cetlstub.dll 4608
tcpipc.dll 6144 / tlcesrv.dll 6144 / celog.dll 7168
Cyrillic/Greek/Latin/Special _City/_Road _inline/_outline .bf (map fonts)
Latin_Road_inline_singleHoriz.bf / Special_Road_inline_singleHoriz_OnlyNumbers.bf
bitmap.skn 4879
horizon_3d_day.png 24310 / horizon_3d_night.png 10805
poi_E.pc 131710 / poi_J.pc 140345 / GeneralPOIs.pc 11495
POI.png / Favorite_01.png / Home_Icon.png / POI_Brands.png / SpecialBitmaps.png
poi_overlay.png / stopover_flags.png / RoadIcons.png / roadicons.ri
RoadIcons_oz.png / RoadIcons_usa.png / tti.png 5520 / tti.te 23940
TTI(da-DK,de-DE,en-GB,en-US,es-ES,es-MX,fr-CA,fr-FR,it-IT,nl-NL,pt-PT,ru-RU,sv-SE).txt
mapconfig_day_(AA..CC).mbf ×9 / mapconfig_night_(AA..CC).mbf ×9
TmcStationlist.dat 11628
MainSkin.skn 12288 / Resource.skn 6828032 / Theme.skn 1449984 / Font.skn 13340672
Lang_(Arabic,Czech,Danish,Dutch,Finnish,French,German,Greek,Hungarian,Italian,
  Norwegian,Polish,Portuguese,Russian,Spanish,Swedish,Turkish,English_UK,English_US).skn
version.exe 5632
SysInitSetting.ini 1950 / NaviModelType.ini 4 / SysmanConfig.ini 1271
SaveFilesList.ini 1161 / UserDataList.ini 174 / EntConfig.ini 558
```
