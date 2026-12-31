# Insertion (tools/insert.py)

* Compiled scripts: a string that fits stays in place; a longer one is appended between the pool and the label
  table, `u32[0]` (label table offset) grows, and the record's pointer words are repointed. Mirrored WDTs likewise.
* EXE and overlays: in place, else the fixed slot, else moved to an arena at `0x80089EB8` (end of `.bss`).
  Pointer words and overlay `lui/addiu` pairs are repointed there. EXE `lui/addiu` references keep the `lui` (it can
  feed several strings): the string moves into room freed by others with the same high half, only the `addiu` changes.
  Memory card messages are repacked inside their own bank.
* The heap is initialised **twice**: `0x800183F4` (libc) and `0x80026BE8` (game, size 0x140000). Both move past the
  arena, or the game's allocator overwrites the strings (names and items turned to garbage).
* Moved pointer-bank Japanese is zeroed: the recompressed EXE only just fits its 0x374D8 bytes. `pandora.compress`
  is an optimal parse, cached in `work/cache/lz`.
* Names (`character` rows) are stored two bytes a letter: the name entry screen edits in two-byte cells.
  Everything is 4-byte aligned; odd addresses broke name drawing.
* `ADVMAIN` `x + -` are two-byte cells: a one-byte string ends the shop's price list after the first item.
* Choice frames: the width immediate before the `DSP_TSW3/5/7` call is raised to text + 32 (max 272).
* Exam questions share their first line with "Question N"; three lines at most.
* The bag list canvas is fixed: an over-wide entry is drawn with character spacing 0.
* Equipment item names drawn at x188, not 176 (`EQUIP_X`).
* Pictures: keyed by original bytes, so every copy on disc changes (`.GRP`, `.PCK`, `.FUS`, MMG tables);
  `ROTENTRY.BIN` gets the new archive headers.
* `RISUTORA.STR` subtitles: `tools/subs.py` + `tools/asm/subs.asm`. Cue bitmaps live in the empty
  `OVERLAY.GRP/DKGM_O.BIN`, loaded to `0x801E1000` while the trailer plays; each 16x240 MDEC column is drawn on
  before `LoadImage`. Seen in game: Omake, Coming Soon, right, right, circle.
