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
* Equipment item names drawn at x188, not 176 (`EQUIP_X`). Equipment slot labels (`SLPS_023.91_000C38`) drop the
  Japanese 14px indent before `Shield` (`{xy:0E20}` -> `{xy:0020}`) so all four slot labels left-align.
* Camp & battle UI polish (`tools/asm/english.asm`, `tools/insert.py`):
  - Camp main menu bypasses the 47-byte stack copy (`0x8001b3fc`/`0x8001c37c`) and centres all 5 labels within 1px
    (`SLPS_023.91_000598`); camp item categories align to the 78px highlight bar (`0x8001fe0c`, `SLPS_023.91_000CF0`).
  - Status screen name separator changes `・` (`0x8145`) to ASCII space (`0x8020` at `0x8001b788`/`0x8001b7a4`).
  - Camp formation stat columns shift (`0x8001a5f0`/`0x8001a614`/`0x8001a638`) so 3-digit HP/ATK/DEF never touch labels.
  - Party target/battle status bar (`0x80079bea`) uses proportional font 0 instead of 9px fixed font (`-1`), keeping
    names crisp (`Daik` instead of `D a i k`).
  - `BATTLE.BIN` command bar text window moves up 2px (`0x801cf094`: `0x9c` -> `0x9a`; `0x801cf148..0x801cf154`
    reordered) so English baselines clear the party frame border.
* Pictures: keyed by original bytes, so every copy on disc changes (`.GRP`, `.PCK`, `.FUS`, MMG tables);
  `ROTENTRY.BIN` gets the new archive headers.
* `RISUTORA.STR` subtitles: `tools/subs.py` + `tools/asm/subs.asm`. Cue bitmaps live in the empty
  `OVERLAY.GRP/DKGM_O.BIN`, loaded to `0x801E1000` while the trailer plays; each 16x240 MDEC column is drawn on
  before `LoadImage`. Seen in game: Omake, Coming Soon, right, right, circle.
