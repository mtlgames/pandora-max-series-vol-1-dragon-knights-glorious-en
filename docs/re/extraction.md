# Phase 4 extraction

Run `python -X utf8 tools/extract.py --check` from the repo root. It verifies the dump and cached source
files, decompresses the EXE, parses the original text again, checks every byte roundtrip and compares
all source columns with `script/*.tsv`. Use `--write` to create missing files. It never overwrites an
existing translation. These results supersede the phase 1 estimates in [text.md](text.md).

## Translation files

11,566 rows in 137 UTF-8 TSVs. Keep seven fields, including empty fields. Read by splitting on tabs.
The ID is the filename and a six-digit hexadecimal offset in that file. EXE offsets start at the
decompressed body (RAM 0x80010000), overlay offsets at 0x801C9EB8. `kind` is a source category.
`refs` lists known pointer word locations in hex, including unaligned VM operands. It does not list
MIPS instruction pairs, fixed-stride lookups or every overlay reference. Empty refs do not imply unused text.

`dup` identifies the first equal TITLE.TXT string for 12 repeated titles and 93 script lookup keys.
Preserve every line index and use the same English for each group. `jp` preserves spaces, punctuation
and controls. Translate into `en`. `bytes` counts the original payload excluding terminators.
For table controls in `tbl/controls.tbl`, arguments are hex bytes in file order. The game has five
custom two-byte glyphs including !! and !?. Treat those separately from ASCII in the English codec.

## Verified script boundaries

* 120 scripts from SYSD.GRP and three from DATA.GRP (WORLDMAP and HARUKI_2/3). The five nested WDT
  copies have identical bytecode and pools. Preserve each copy's own trailing label table on insertion.
* `tools/dkg_text.py` scans byte-aligned 03 + u32 references past the last label target and verifies
  that all operands precede the first string. Every pointed block ends at the next pointer or the
  label table. Plain C strings come first. Only the two pool transitions allow 0–3 alignment bytes,
  which can be nonzero. No unexplained gaps, interior VM targets or unknown commands remain.
* Of 26,607 blocks, 11,265 are assets or special keys, 1,823 are label operands, 563 are empty data,
  and 93 are title keys (01 5C). Keep assets, labels and empty data unchanged. JIKKEN.DAT has no
  translation rows. FILELIST.TXT and LABEL.TXT are lookup data. TITLE.TXT has 110 CRLF records and EOF.
* The other 12,863 blocks use the renderer and **four terminating zero bytes**. 2,449 are control-only
  (including an empty renderer block). Keep them. 10,414 contain glyphs. Of these, 2,471 contain
  embedded zeros. Following command lengths resolves the apparent malformed commands from recon.
  `tools/debug/strview.py --script` indexes the glyph-bearing records only, in offset order.
* The independent kana scan also found DATA.GRP/EVENT00..02.DAT. Each has one 03 operand and no
  label table. EVENT01 uses the renderer at 0x30. EVENT00 and EVENT02 have a two-byte prefix and
  dialogue at 0x34 using literal ^m and ^M, escaped as {caret_m} and {caret_M}. No direct filename
  reference was found in the main scripts, EXE or overlays. Their reachability is unverified.

## Static text and coverage limits

`tools/static_text.py` lists the exact packed ranges, alignments, fixed slot starts and pointer banks.
The 792 EXE records include 751 pointer references, the time format at 0x280FC, the status template at
0x69BE0 and the save menu starting at 0x6A71C. Keep the three script label literals, empty targets,
spacing and controls. The BIOS card title is a 46-byte CP932 field followed by an 18-byte clock. Keep
the clock at 0x5C9CA. Runtime code updates it.

All 14 overlays were scanned. The 185 records in ten include command labels at BATTLE+0x11038,
MINI3D text from 0x204, casino labels in BJ, POKER and SLOT, and a MOVE2D emoticon. The NAME grid
has six pointers at 0xC68 to six 50-byte rows at 0xC80 (24 two-byte cells and a newline each).
Keep row geometry and test selection separately from rendering. ADVMAIN has separate references
to the plus sign at 0x2C4 and spaces at 0xD64 after position commands. Control-only templates and
numeric glyph lookup tables are engine data. Preserve fixed-stride arrays until their users are patched.

The check covers the original ranges, pointer inventories and a separate kana scan. It cannot prove
visibility, discover every glyph built by instructions, or check Japanese baked into graphics or video.
Use the marker tour to find those cases and distinguish live dialogue from debug and unused text.
The cold-boot viewer showed 01_00.DAT at 0x8A8F after a zero spacing argument, and all three pages
of both 0x8F03 and 0x902C. See `work/qa/extract_view/` and `work/qa/extract_multi/`.
