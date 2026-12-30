# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build. Extraction passed.
- **Done:**
  - phase 0: repo wired (hooks, `rom.sha1`, build, check), tools fetched, emulator selfcheck passes, identity build
    already byte-identical (`tools/build.py --identity`, `tests/test_build.py`).
  - phase 1: full research and recon recorded in `docs/re/` (`disc.md`, `archives.md`, `compression.md`, `exe.md`,
    `font.md`, `text.md`, `graphics.md`, `fmv.md`).
  - phase 2: complete debug tool built and verified (`59/59 ok`, 0 misses, 0 duplicate proof shots):
    - `tools/debug/warp.lua` + `tools/debug/scenes.tsv`: 56 cold-boot warps covering all 13 active overlays (`0x05..0x11`
      at `0x801C9EB8`), Title/Omake/Gallery/Minigames/Options/Sound Test/Achievements/Demo/Trailers, dev menus, Name Entry,
      Save/Load, Shop Buy/Sell, Chapters 1–4 + Side Story + Gocha Chiru, World Maps, 5 2D Dungeons, Camp Menus (Status,
      Items, Skills, Equip), 3 Battles (normal, boss, skills submenu), all minigames & part-time jobs, Game Over, Endings,
      and Credits, plus opt-in `GOD` / `FAST` cheats.
    - `tools/debug/strview.lua` + `tools/debug/strview.py`: cold-boot string viewer hooking `0x8002313C` on the framed
      dialogue box (`289×70`), instant-rendering queued strings page by page with `TEXT <id>` logging and contact sheets
      (verified on 2×8 strings from `01_00.DAT` in `work/qa/strview_test5/` and `work/qa/strview_dialogue/`).
    - `tools/debug/save.py` + `tools/debug/save_layout.md` + `tests/test_save.py`: mapped full `PandoraBox950Sys` `.mcd`
      save format and `0x8006C238` variable descriptor table (`0xA21` bytes at RAM `0x80089EC8`, 256×3B inventory slots,
      no inner checksum, PS1 directory XOR checksum). Generated game-written `work/saves/base.mcd` and 3 edited saves
      (`test_ch1_max.mcd`, `test_ch2.mcd`, `test_ch3.mcd`), all 3 proven to cold-boot load into gameplay (`0x800863D0=0x01`)
      via `scene_states.py regen --sav-cases`.
  - phase 3: `python -X utf8 tools/build.py --identity` passed on 2026-12-31. The unpatched rebuild
    `build/identity.bin` matches the original 196,349,664-byte dump (SHA-1 `9542d352a8b8bcc746e9d25afac61fa9ce6adc3e`).
  - phase 4: `python -X utf8 tools/extract.py --check` passed. 11,566 translation rows in 137 TSVs, covering
    123 compiled scripts, 5 PCK mirrors, 3 headerless events, 110 titles, the decompressed EXE and 10 overlays.
    See [extraction notes](re/extraction.md) for exact counts, protected data, duplicate keys and fixed slots.
    The string viewer now preserves embedded zeros. Cold-boot proof in `work/qa/extract_view/` and
    `work/qa/extract_multi/` (both three-page strings reached the end). All 10 project tests passed.
- **Next:** read the extraction notes and phase 5 references. Prove the font strategy in-game, build and boot
  the marker disc, check for missed strings and false positives, then measure every box group for `boxes.py`.
  Keep title keys synchronized and patch both copies of each mirrored WDT. The current build is still Japanese.
- **Open bugs:** none.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run; scripted input works); Redump hash check
  (.bin: 196349664 bytes, CRC-32 75871740, MD5 3fca8d945da7e1455f55699a2704026c).
- **Waiting on the user:** nothing blocking. When convenient: open `tools/pcsx/pcsx-redux.exe`, load the disc and check
  the keyboard moves the menus; later in phase 6/9 confirm preference on `RISUTORA.STR` (default plan: runtime subtitle
  overlay so patch stays well under 16 MB).
