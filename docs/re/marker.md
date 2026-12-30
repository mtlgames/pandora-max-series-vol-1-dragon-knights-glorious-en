# Phase 5 marker disc

Run `python -X utf8 tools/marker_check.py` from the root. This verifies extraction, builds
`build/dkg_marker.bin` and its cue, smoke boots, runs the pen tests, tours the 56 scenes and
15 additional routes with the interpreter, checks the font fallback hook and runs
`boxes.py work/marker/text.tsv docs/boxes.tsv`. No translated strings are needed to run it.
For just the disc use `python -X utf8 tools/build.py --marker`. The normal build still takes
the unmodified path. Keep this debug disc separate from player builds.

## What the IDs mean

`work/marker/index.tsv` maps source IDs to compact base-36 tags and actual inserted bytes.
Search column two for the tag inside brackets. Very short fields omit brackets. Different
pieces of a single template can repeat the same tag. Probe words stop at the original byte
allocation. Separate viewer probes fill lines exactly. The marker encoder removes Japanese
punctuation grouping but keeps the other binary commands and their arguments. Name cells,
clock separators and BIOS text have their own encoding. Title duplicates and keys share
one tag and byte sequence. TITLE.TXT keeps the full record length before CRLF.

Of 11,566 rows, five are formatting alone. Leave these intact and skip translator dispatch
for them (see `marker.TEMPLATES`). Two MINI3D counters are controls, two NAME strings are
positioned underscore rulers with substitutions, and the FE HP/TP template uses the tiny
numeric alphabet. Of the 11,561 remaining IDs, 34 are diagnostic strings with no normal game
box and one is the BIOS card title. Keep diagnostics inside their original byte slots,
preserve printf arguments and encode the 46-byte BIOS prefix as fullwidth CP932. The six
grid rows are an engineering task. The marker layout includes upper and lowercase letters,
numbers and punctuation. The confirm route edits an existing two-byte name with the grid.

## Engine and data

* `tools/asm/english.asm` patches the decompressed SLPS body. In the draw stream, 01–1F
  are command lengths. 20–7E are printable ASCII, with lookup key 80xx. Bytes above 7F
  still start a two-byte glyph. In particular 80xx can be stored as two actual bytes in
  names. Both callers of 80024328 add two to s1. The return delay slot subtracts one
  for ASCII, after any font fallback. t4 survives 800231C4. The six extra instructions
  at 800109A0 use zero padding outside the seven item descriptions. The build checks the
  touched words and assembles with warnings fatal. Repack via `pandora.compress` and
  verify the decompressed result before writing. The self-loader and disc LBAs stay put.
* The font in `tools/english_font.py` adds printable ASCII while keeping each file's
  original allocation. Variable glyphs have 3–7 pixel advances. Normal spacing is 1,
  so measure a line as sum of advances plus spacing between letters only. Spacing FF
  means -1. The old double-byte !!, !?, LL, RR and __ codes now display as two ASCII
  characters. Do not use the Japanese table to encode ordinary English characters.
* The game indexes slot numbers as signed bytes. FF at 8006C0A8 points to a fixed
  9-pixel font at 8006AB28 in the executable. FE at 8006C0A4 points to an 8-high
  numeric font at 8006AA18. Keep FE unmodified. The FF grid step is 9+3, while a name
  uses 9+1. The slot-one font file alone cannot fix name entry. Character markers use
  pairs even when their displayed length is odd. The debug fonts trade kanji and the
  FF kana bank for Latin letters. Before release, handle old custom names from Japanese
  saves and retest load, edit, save and battle. The marker proof uses fresh names.
* MINI3D changes slot zero after the level number fades. Its 33-glyph font occupies
  0x8D8 bytes at ETC.MAG+0x124. `tools/asm/maze.asm` reuses FF at 801CFADC. Verify
  `work/marker/extra/maze_help/final.png` and `maze/final.png` under the same parent.
* ADVMAIN+2A4 is a two-byte inline field. Use 8078 for x. The check requires the
  quantity command directly after this glyph in both shop logs. Test other formatted
  copies with nonzero bytes through the end of any literal copied at a fixed length.

## Width proof and limits

[boxes.tsv](../boxes.tsv) records the measured layout families. The export assigns
11,526 IDs to 11,980 placements. Use the smallest applicable value in
`work/marker/limits.tsv` and the line counts, gaps and anchors in the notes column.
Do not treat the JP byte allocation as the width. The gate uses px mode for these
fonts. It tests the engine now. Translation fit still needs the English pixel lint,
including substitutions, indentation, explicit xy, font changes and page breaks.

* `BOX_TRACE` in warp.lua logs window dimensions, origin, spacing, leading and font at
  80024170, after both width comparisons. 800231EC catches actual fallback stripes.
  Look in `work/marker/tour/_run/SCENE/log.txt` or `work/marker/extra/CASE/log.txt`.
* The live 289x70 viewer logs the end of every glyph. It verifies all 95 printable
  characters, double spaces, grouping, a dynamic name, and two full pages. The last
  line stops at 269 to leave 20 pixels for the icon. The viewer resumes without the
  normal button handler, so the test sends clear after page. Exact-width probes set
  the window width for each distinct limit from 15 through 289, fill it and force one
  more W onto the next line. The 304-wide detail panes were measured on the actual
  camp and battle screens. The three location, stat and partner samples use constrained
  viewer windows. Their original menu callers were not reached directly.
* In compiled scripts, a 01 06 06 call's label offset is the end of its signed
  displacement plus that displacement minus 16. The export uses the nearest preceding
  display routine and the 0B/03/05 opcode and slot. DSP_TSW3/5/7 construct the frame
  from E1[1]. Constant expressions such as 208 minus 110 give a 98-pixel window.
  Subtract 32 for the cursor and jewel. See `extra/prompt` and `extra/decide` for the
  98 and 258 cases. DSP_TSWTS2 uses a fixed 130x201 canvas, leaving 98 pixels for
  the bag list in `extra/bag`. DSP_WIN_I has a 208-pixel body and variable height. DSP_TTW uses
  E1[2] for width. The same script can open both dialogue and narration.
* Static call proximity cannot resolve every jump or runtime-built string. The viewer
  tests the renderer independently of the original caller. The tour samples real
  contexts and does not visit every line. Headerless EVENT reachability is still
  unknown. Recheck affected layouts once real prose replaces tags, especially where
  a frame changes size, a translated byte pool grows or several fragments share a line.
  The marker builder only writes within existing slots, including the five mirrored
  WDT pools. Phase 7 will need relocation for longer translations.
