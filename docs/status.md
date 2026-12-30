# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool: not started. Last build: unpatched, equal to the dump (2026-12-31).
- **Done:**
  - phase 0: repo wired (hooks, `rom.sha1`, build, check), tools fetched, emulator selfcheck passes, identity build
    already byte-identical (`tools/build.py --identity`, `tests/test_build.py`).
  - phase 1: full research and recon recorded in `docs/re/` (`disc.md`, `archives.md`, `compression.md`, `exe.md`,
    `font.md`, `text.md`, `graphics.md`, `fmv.md`):
    - No prior English patch or public RE tools found.
    - `SLPS_023.91` self-decompresses via Pandora Box 32-bit word-interleaved LZSS (`0x80137500`) from `0x80100000`
      to `0x8000fff8..0x80084000` (`PC0=0x800183b8`, `$gp=0x80083780`, BSS `0x80083a80..0x80089eb8`, heap
      `0x80089eb8..0x801c9eb8`, all 14 overlays in `OVERLAY.GRP` load at `0x801c9eb8`, stack top `0x801ffff0`).
    - All 20 `.GRP`/`.BIN` archives use one uniform format mirrored in `ROTENTRY.BIN`; `DATA.GRP/*.PCK` uses
      `DATALINKER_V1.00` (with 5 duplicate `.WDT` scripts and 223 duplicate + 234 unique graphics).
    - Font engine (`0x800231c4`, `0x800240fc`) already uses native 2bpp proportional VWF (`FONT.GRP/DKGFONT.BIN` etc.);
      no BIOS `Krom2RawAdd` calls anywhere.
    - Text encoding is Shift-JIS + 5 custom 2-byte symbols (`!!`, `!?`, `LL`, `RR`, `__`) + 36 length-prefixed control
      codes (`0x00..0x23`, jump table `0x80023640`). Mapped all 123 unique compiled scripts (`0x03 <u32>` string-pool
      offsets; 13,960 JP strings), `SYSD.GRP/TITLE.TXT`, `SLPS_023.91` (5 text clusters + 8 pointer tables at
      `0x80078f48..0x80079c94`), and 6 text-bearing overlays (`ADVMAIN`, `BATTLE`, `DKGD_O`, `DKGT_O`, `MINI3D`, `NAME`).
    - Exhaustive graphics-text survey across 1,402 decoded images + `ocr_jp.py` + contact sheets recorded in
      `docs/re/graphics.md`, plus all 3 `.STR` movies in `docs/re/fmv.md` (`RISUTORA.STR` has burnt-in JP; note
      `patchaudit.py` 16 MB carry limit).
- **Next:** phase 2 (Debug tool). Build `tools/debug/warp.lua`, `tools/debug/scenes.tsv`, string viewer, and
  `tools/debug/save.py` (map PS1 memory-card save layout + checksum). Note `SYSD.GRP/01_00.DAT` already contains a
  developer scene-jump menu (`デバック用スタート`, `シーン２..６`, endings) and `SYSD.GRP/LABEL.TXT` lists 40+ jump
  labels—great starting points for scene warps. Verify `scene_states.py regen` exits 0.
- **Open bugs:** none.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run; scripted input works); Redump hash check
  (.bin: 196349664 bytes, CRC-32 75871740, MD5 3fca8d945da7e1455f55699a2704026c).
- **Waiting on the user:** nothing blocking. When convenient: open `tools/pcsx/pcsx-redux.exe`, load the disc and check
  the keyboard moves the menus; later in phase 6/9 confirm preference on `RISUTORA.STR` (default plan: runtime subtitle
  overlay so patch stays well under 16 MB).
