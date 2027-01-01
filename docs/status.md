# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release. Complete on 2026-12-31 on English disc SHA-1 `7cb8c8b1e60221cad4732307cc9160bb98526b4c`.
  Release zip built and verified at `release/DragonKnightsGlorious_EN_v1.0.zip` (3,189,693 bytes, SHA-1
  `4c1e63a77ae0d273bc0cc4b29c179b82a4958f05`; patch `DragonKnightsGlorious_EN_v1.0.xdelta` 3,185,563 bytes, SHA-1
  `ebc8df3795c824b22c1f3c5b72e8689b389cbe59`). Published on 2027-01-01 at the owner's request: repo public,
  [release v1.0](https://github.com/mtlgames/pandora-max-series-vol-1-dragon-knights-glorious-en/releases/tag/v1.0).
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
  - phase 8: full 80-scene cold-boot QA tour (`tools/tour.py`) + 2x dialogue box crops (`pause_wrap` included) + JP
    reference twins (`work/qa/tour_jp`) + 3 stress saves (`stress_wide.mcd`, `stress_min.mcd`, `stress_ch4.mcd`),
    all on final build `3283e9a358eedebf84827be3b8bf847092000719`:
    - Visual QA gate (`qa_gate.py check` via `vqa.py claude:claude-sonnet-5-6 --passes 2`): **95/95 sheets ok**, 0
      issues, 0 changed, 0 stale, 0 polish unticked; `qa_gate.py scope`: 0 scenes to re-tour.
    - Fixed during QA: camp main menu stack truncation & centring (`SLPS_023.91_000598`), camp item category box
      alignment (`0x8001fe0c`), camp formation stat columns, status full-name separator, camp/battle party bar
      proportional name font (`0x80079bea`), `BATTLE.BIN` command bar 2px vertical clearance (`0x801cf094`/`0x801cf148`),
      equipment `Shield` indent (`SLPS_023.91_000C38`), *Gocha Chiru* title cards, and `warp.lua` battle equipment IDs.
    - Centred boxes (`inkbox.py --tol 2`): `camp_main` (5/5 rows within 1px) and `camp_items` (5/5 rows within 2px) pass.
    - Width gate (`boxes.py`): 0 problems across 11,980 placements / 49 groups.
    - Text coverage (`textcover.py`): `11,430/11,561` strings shown, `131` waived (`docs/text_unshown.tsv`), 0 failing.
    - Smoke boot (`emu.py --smoke`) and full `tools/check.py` (all unit tests, romdiff, lint, `gfx.py check`) pass.
  - phase 9: `python -X utf8 tools/release.py --version 1.0 --force` exited 0 on 2026-12-31 on final English disc
    `build/dkg_en.bin` (196,733,040 bytes, CRC32 `2486B5C4`, SHA-1 `7cb8c8b1e60221cad4732307cc9160bb98526b4c`):
    - Playtesting: 6 agent playtest sessions (`ch1`, `ch2`, `ch3`, `ch4`, `dungeon`, `bonus`) exported 24 issues into
      `docs/bugs.md`; all 24 resolved and ticked (20 fixed with systemic sweeps, 4 verified non-bugs waived with proof).
      Key fixes: widened 1-line world-map location windows across all 5 `.WDT`/`.PCK` maps (`tools/insert.py`),
      tightened 24 weapon/armor/shield descriptions so Shop Buy/Sell stats fit on line 2, converted trailing `{pause}`
      on `FLOW` strings to `{page}` and preserved mid-string `{leading:..}` (`tools/tlform.py`), swept 71 missing
      closing-quote periods and concatenated fragments, tightened chapter title card inner margins (`gfx/cards.tsv`),
      aligned Camp Formation header & full words `HP` / `Attack` / `Defense` with 9 px right margin (`tools/asm/english.asm`),
      widened `BATTLE.BIN` command highlight (`0x9614`), shifted `DKGT_O.BIN` Extras book icon (`0x3050`), and indented
      post-load Continue/Return choices.
    - Story pass (`work/qa/story/manifest.tsv`, `claude:claude-sonnet-5-6`): **16/16 chapters ok**, 0 missing, 0 not ok,
      0 stale; `docs/polish.md` and `docs/bugs.md` 100% ticked.
    - Visual QA (`work/qa/manifest.tsv`, `vqa.py claude:claude-sonnet-5-6 --passes 2`): full 80-scene cold-boot tour on
      `7cb8c8b1`, **95/95 sheets ok**, 0 changed, 0 stale; `qa_gate.py scope`: 0 scenes to re-tour.
    - Leftover Japanese (`tools/jp_check.py`, waivers in `docs/jp_kept.txt`): **0 leftover Japanese runs** across EXE,
      all 14 overlays, titles/events, and 128 scripts (10,565 live pointers).
    - Coverage & widths: `textcover.py` **11,430/11,561 shown, 131 waived, 0 failing**; `boxes.py` **0 problems**;
      `tools/check.py` (all tests, romdiff, lint, `gfx.py check`) and `emu.py --smoke` pass.
    - Release packaging: 4 project-page screenshots committed in `docs/screenshots/01-title.png`..`04-menu.png`;
      `README.md` and `docs/release/README.md` filled with base/patched hashes, status table, cold-boot note, known
      issues, and AI disclosure; `DragonKnightsGlorious_EN_v1.0.xdelta` (3.0 MB) generated, re-applied to clean dump
      with byte-identical match, audited clean by `patchaudit.py` (`4.5 MB` carried, `0.0 MB` original verbatim), and
      packaged into `release/DragonKnightsGlorious_EN_v1.0.zip`.
- **Next:** player bug reports (GitHub issues). `build/`, most of `work/` and the emulator tools are deleted after the
  release (the skill's `clean.py`): run Tools, then Build, from AGENTS.md first.
- **Open bugs:** none known. Accepted limitations documented in `README.md` and `docs/release/README.md`: pre-existing
  Japanese saves with custom kanji names cannot render kanji in the English 9 px font (start a new game or rename);
  sampled tour does not reach every branch or unused legacy `EVENT`.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run; scripted input works).
- **Waiting on the user:** optional review of D12/D13 shortened titles/credits in
  [decisions.md](decisions.md) ("Cute Food Thief", "Off with Porche", FREDERIC CHOPIN, ERIK SATIE).
