# Disc

One Mode 2 data track, 26 files in the root, no folders. Boot file `SLPS_023.91` (`STACK = 801fff00` in `SYSTEM.CNF`).

- **verified** (`tests/test_build.py`): `dumpsxiso` + `mkpsxiso` 2.30 with no edits gives the dump back byte for byte
  (SHA-1 `9542d352a8b8bcc746e9d25afac61fa9ce6adc3e`), and an edited file reaches the image.
- **verified** (web search, 2026-12-31): no prior English fan translation patch, disassembly, or public RE tools exist
  for *Pandora Max Series Vol. 1: Dragon Knights Glorious* (`SLPS-02391`, Pandora Box, 1999-11-18). Japanese
  walkthrough wikis document chapter branches and endings.

All 26 files on disc (**verified** by header/archive parsing and EXE/overlay disassembly):

| File | Size | Sectors | Role (verified) |
|---|---:|---:|---|
| `SYSTEM.CNF` | 70 | 1 | PS1 boot config (`BOOT = cdrom:\SLPS_023.91;1`, `STACK = 801fff00`) |
| `SLPS_023.91` | 229,376 | 112 | Main executable, self-compressed with Pandora Box LZSS (`0x80100000` -> `0x80010000..0x80084000`, `PC0=0x800183b8`) |
| `ROTENTRY.BIN` | 63,708 | 32 | Master file index: root table of 23 entries (20 archives + 3 STR files) + 4-byte-aligned concatenated headers of all 20 archives |
| `OVERLAY.GRP` | 401,408 | 196 | 14 code overlays (`.BIN`), all loaded at RAM `0x801c9eb8` (6 contain Japanese text) |
| `SYSDATA.GRP` | 380,928 | 186 | System data: `FONT0.BIN`, `FONT.BIN` (used by `NAME.BIN`), `SYSSE.VAB` |
| `FONT.GRP` | 221,184 | 108 | Main 2bpp proportional fonts: `DKGFONT.BIN` (main), `CHILLFNT.BIN` (Gocha Chiru bonus), `ROLLFONT.BIN` (credits) |
| `DATA.GRP` | 15,984,640 | 7,805 | 174 files: 86 `DATALINKER_V1.00` `.PCK` bundles (containing `.DIV`/`.MSK`/`.ANI`/`.TIM`/`.WDT`/`.INI`/`.DAT`), 82 loose `.DAT` (sprite anims + 3 compiled scripts: `WORLDMAP.DAT`, `HARUKI_2.DAT`, `HARUKI_3.DAT`), 1 `.MAP`, 3 `.RTD`, 2 `.INI` |
| `SYSG.GRP` | 20,480 | 10 | 5 system graphics (`TAMA.ANI`, `TAMA.DIV`, `SHILD.DIV`, `SWORD.DIV`, `WARNING.TIM`) |
| `GRAPH.GRP` | 31,795,200 | 15,525 | 1,365 graphics files: 833 `.DIV`, 277 `.ANI`, 218 `.MSK`, 37 `.TIM` (backgrounds, portraits, chapter cards, area banners, UI) |
| `SYSD.GRP` | 4,847,616 | 2,367 | 192 files: 120 compiled scenario/map/system scripts (`.DAT`/`.WDT`), 68 `.INI`, `DEFANI.DAT`, `FILELIST.TXT`, `TITLE.TXT`, `LABEL.TXT` |
| `SOUND00.GRP` | 15,337,472 | 7,489 | 329 files: 230 `.VAB`, 95 `.SEQ`, 4 developer note `.TXT` files (not shown in-game) |
| `SISOUND.GRP` | 202,752 | 99 | 2 files (`YBGM00.SEQ`/`.VAB`, *Shisha no Yobu Yakata* trailer BGM) |
| `BTL_BG.GRP` | 598,016 | 292 | 16 battle background `.DIV` files (`BF000..BF015.DIV`, 8bpp LZ) |
| `BTL_EFC.GRP` | 4,515,840 | 2,205 | 170 battle effect files (85 `.VAB`, 85 `.BIN` effect data) |
| `BTL_EG.GRP` | 1,067,008 | 521 | 97 battle enemy graphics (55 `.DIV`, 42 `.ANI`) |
| `BTL_SND.GRP` | 1,155,072 | 564 | 11 battle audio files (6 `.VAB`, 5 `.SEQ`) |
| `DKGT.BIN` | 6,174,720 | 3,015 | Title screen, Options menu, Omake menu & Credits assets (70 files: 51 `.TIM`, 5 `.FUS`, 2 fonts `DKGFONT.BIN`/`ROLLFONT.BIN`, 1 `.MAP`, 11 audio) |
| `DKGG.BIN` | 5,761,024 | 2,813 | 37 gallery CG `.TIM` files (`B036..B165.TIM`, 16bpp) |
| `DKGD.BIN` | 13,950,976 | 6,812 | 212 files: Opening intro & Pandora Max Series preview trailer assets (169 `.TIM`, 8 `.FUS`, 2 fonts, 33 audio) |
| `DKGM.BIN` | 1,001,472 | 489 | 21 menu/status assets (`DKGFONT.BIN`, `MENU.FUS`, `FACE.FUS`, `CH00..04*.TIM`, `FICON.TIM`, `MINICH.TIM`, `BACK_G99.TIM`) |
| `DACT.BIN` | 587,776 | 287 | 4 action minigame (100-Defeat) graphics (`NEWPACK.FUS`, `ACTSET.FUS`, `EXPLAIN.TIM`, `EXPLAIN2.TIM`) |
| `MINI3D.GRP` | 1,982,464 | 968 | 15 3D labyrinth minigame assets (3 `.MAG`, 5 `MG3D_00..04.DAT`, `COIN.ANI`, `WINDOW.DIV`, 5 audio) |
| `MMG.BIN` | 837,632 | 409 | 19 casino minigame assets: `BJ.BIN`, `SL.BIN`, `PK.BIN` (LZ-compressed TIM packs) + 16 audio |
| `PANDORA.STR` | 2,578,944 | 1,104 | Mode 2/2336 MDEC+XA movie: Pandora Box logo animation (224x192, 189 frames) |
| `MOVSMP.STR` | 1,024,000 | 500 | Mode 2/2048 video-only MDEC movie: 3D dragon fly-in cutscene (320x240, 50 frames) |
| `RISUTORA.STR` | 32,461,056 | 13,896 | Mode 2/2336 MDEC+XA movie: *Risutora no Asa* preview trailer (320x239, 1,389 frames, burnt-in JP text) |
| `DUMMY.BIN` | 31,752,000 | 15,504 | Zero-filled outer-track padding (31.75 MB) |
