# FMVs (`.STR`)

**Verified** by sector-header inspection (`recon9.py`) and `str2352.py` + `ffmpeg` decoding (`work/re/sheets/str_samples.png`).

| File | Size | Sector size | Frames | Resolution | Audio | Contents & translation impact |
|---|---:|---:|---:|---|---|---|
| `PANDORA.STR` | 2,578,944 | 2,336 (Mode 2) | 189 (~12.6 s) | 224×192, 15 fps | XA 37.8 kHz stereo (music/SFX only) | Pandora Box spinning cube logo on boot. No Japanese text or voice; no edit needed. |
| `MOVSMP.STR` | 1,024,000 | 2,048 (video only) | 50 (~3.3 s) | 320×240, 15 fps | None | Short 3D CGI dragon fly-in cutscene (referenced from `SYSD.GRP`). No text or voice; no edit needed. |
| `RISUTORA.STR` | 32,461,056 | 2,336 (Mode 2) | 1,389 (~92.6 s) | 320×239, 15 fps | XA 37.8 kHz stereo | Preview trailer for *Risutora no Asa* (Omake -> Trailers menu). Contains heavy burnt-in Japanese text cards and dialogue captions throughout. |

### Note on `RISUTORA.STR` and `patchaudit.py`

- `RISUTORA.STR` is **32.4 MB**. Re-encoding it to burn English subtitles/replacements would carry >16 MB of original
  video footage in the xdelta3 patch, exceeding `patchaudit.py`'s `MAX_CARRY_MB = 16` limit.
- Options to resolve in Phase 6/9 (owner decision or runtime code):
  1. **Runtime subtitle overlay**: hook the `RISUTORA.STR` player in `SLPS_023.91` (`0x80010114`) to draw timed English
     subtitles over the live MDEC frames using the game's own font engine (0 MB video carry, passes `patchaudit.py`).
  2. **Re-encode only altered macroblocks / full re-encode** (requires owner ruling in `docs/decisions.md` if carry
     exceeds 16 MB).
  3. **Leave the Omake *Risutora no Asa* trailer video Japanese** (requires owner ruling in `docs/decisions.md`).
- **Chosen (D11): option 1, the runtime overlay.** The English is ready in `tbl/risutora_subs.tsv`: 29 cues, first and
  last frame (0-based), place, JP, English with `|` line breaks, and where the wording comes from. The cues are cut and
  timed to the decoded movie's own shots: at most two lines of 40 characters and 15 characters a second
  (`tests/test_subs.py`). A cue may run on over black, never into the next picture.
- Phase 7 builds the hook. Lettering: white with a dark outline of 2 px or more and a soft shadow, no backing box. The
  burnt-in Japanese stays visible, so `place` keeps clear of it: `top` for the typed dialogue captions (their Japanese is
  at the bottom), `bottom` for the cards. Two cards fill the whole picture (frames 803 and 886): there the outline alone
  separates the two.
- The same trailer also exists as an in-engine version: `DKGD.BIN` cards (`gfx/risutora.tsv`) plus captions
  `DKGD_O.BIN_000604` to `_0008C0`. Movie names in the unpacked EXE are lower case (`Pandora.str` at 0x40, `risutora.str`
  at 0x11C). **Not checked:** which version the Trailers menu plays. If it is the in-engine one and nothing opens
  `risutora.str`, no overlay is needed. Check that first.
