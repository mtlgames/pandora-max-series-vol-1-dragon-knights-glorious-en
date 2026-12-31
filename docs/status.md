# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator. Not started. The English disc builds (`tools/build.py`); phase 7 passed on 2026-12-31.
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
  - phase 5: `python -X utf8 tools/marker_check.py` exited 0 on 2026-12-31. Marker SHA-1
    `0b6b27d4a44b4fe0f59a1dabb565dd1ac1450999` at `build/dkg_marker.bin`. Smoke passed, 56/56
    warps and 15 extra routes, 113 exact widths, printable ASCII, dynamic name, two pages and three
    constrained field probes. No glyph fallback in the traced routes. `boxes.py` reported 0 problems
    on 11,980 placements in 49 groups. All 14 tests passed. See [marker notes](re/marker.md).
  - phase 6: all 11,566 rows in `script/` are English (`batches.py lint`: 0 problems). Every batch was reviewed by codex
    (`tools/review.py`), then the exam questions against the library books. After the harness review of phase 6 the
    story pass was redone: each of the 16 chapters was read in full again after its last change, and has its own `ok`
    in `work/qa/story/verdicts/` (older rounds: `reports_round*`, `archive/`). `docs/polish.md` is fully ticked; the
    Minors turned down say why (`tools/polish.py`). The 13 graphics groups in `gfx/*.tsv` are redrawn in `gfx/out/` and
    pass `gfx.py check`, source PNG included. `RISUTORA.STR` has 29 English cues in `tbl/risutora_subs.tsv`, timed to its
    shots (`tests/test_subs.py`).
  - `tlform.compose` now carries the pixels already used across a `{pause}`, keeps the space after it and counts the
    closing quote. `tests/test_tlform.py` measures every finished line of the script. Still to see on screen in phase 7:
    a pause that breaks the line (`01_00.DAT_00C9DC`).
  - phase 7: `tools/insert.py` puts the whole script, the 238 redrawn pictures, the fonts and the `RISUTORA.STR`
    subtitle overlay on the disc ([insert notes](re/insert.md)). `tests/test_insert.py` is the romdiff: writes only in
    allowed ranges, every script pointer resolves to its English. All 59 scene warps and saves load on the English build;
    the subtitle overlay was watched playing from the Omake menu.
- **Next (phase 8):**
  1. QA tour with contact sheets and `qa_gate.py` verdicts (review agent: codex). Set the phase 8 check to a real path
     (`tools/skill.py qa_gate.py ...`); the placeholder `$SKILL` form will not run.
  2. Look at what the phase 7 pass did not: choice frames widened past 208 px, the bag list (spacing 0 on over-wide
     entries, scene not in `scenes.tsv`), equipment with real item names in the x188 column, moved strings in shop
     detail, battle log, level-up, credits, trailers, the name entry after editing a name, saving and loading.
  3. Cold boot every time: savestates carry the old EXE.
- **Open bugs:** none known. Before release: old Japanese custom names in existing saves (the 9 px font dropped kanji);
  the sampled tour does not reach every branch, image or legacy EVENT.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run; scripted input works); Redump hash check
  (.bin: 196349664 bytes, CRC-32 75871740, MD5 3fca8d945da7e1455f55699a2704026c).
- **Waiting on the user:** nothing blocking. When convenient: open `tools/pcsx/pcsx-redux.exe`, load the disc and check
  the keyboard moves the menus; before release confirm preference on `RISUTORA.STR` (default plan: runtime subtitle
  overlay so patch stays well under 16 MB). Also before release, look over the shortened titles and credits: D12 and D13
  in [decisions.md](decisions.md) ("Cute Food Thief", "Off with Porche", FREDERIC CHOPIN, ERIK SATIE).
