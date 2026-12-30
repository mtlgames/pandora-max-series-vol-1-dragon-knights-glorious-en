# Graphics brief - Dragon Knights Glorious (PS1, 1999)

You redraw Japanese text drawn as graphics (cards, menu sheets, trailer captions, posters) in English for a fan patch.
Work only on the groups named in your dispatch, one at a time in the order given, each finished before the next.
Do all the drawing yourself; no subagents. Read files over ~4 KB in parts.

## Read first
1. `work/gfx/<group>.txt` - your images: name, size, bit depth, colours used, path of the original as PNG. View every
   original (Read shows PNGs; make a contact sheet with PIL when they are small or many) and read its Japanese.
2. `gfx/cards.tsv` with `work/gfx/cards_sheet.png` - the pilot. `tools/gfx.py` docstring - the columns and commands.
3. `glossary.md` (names exactly as there), `docs/style-reference.md`, `docs/fonts.md` (only fonts under `fonts/`).
4. `docs/re/graphics.md` - what each group is for.

## How
- Write `gfx/<group>.tsv` with your file-write tool: the header line of `gfx/cards.tsv`, then one row per image in
  `work/gfx/<group>.txt`, every image listed. Tabs between columns, all ten columns, note never empty (`-`).
  `jp` holds the Japanese you read, `en` the English in full, `|` between lines.
- Simple captions (letters on a flat or transparent ground): fill font, size, fill, line, align and rects, then
  `python -X utf8 tools/gfx.py draw <group>`.
- Text over artwork, curved, tilted, coloured per letter or animated in pieces: leave font empty and write
  `tools/gfx_<group>.py`, which draws with PIL from `work/gfx/jp/` into `gfx/out/<group>/` (`from gfx import original,
  lettering, png, OUT`). Running it must rebuild every such picture. Restore the art behind the old text; no flat boxes.
- An image that holds one letter or a few letters of a caption the game assembles or animates: work out the whole
  caption from the neighbours, then divide the English over the same pieces so that they read in order in the same places.
  Spare pieces become fully transparent (keep one opaque pixel out: a blank picture is allowed there; say so in note).
- An image without Japanese (art, already English) gets a row with note `keep: <what it shows>` and nothing drawn.
  `keep` never means "too hard".
- The game's palette is fixed: `tools/gfx.py check` maps your colours to the nearest one the picture has. Look at the
  result, not at your PNG: `python -X utf8 tools/gfx.py sheet <group>` shows original and English as the game draws them.
  4-bit pictures have 16 colours; avoid gradients the palette lacks.

## Style
- Match the original's kind of lettering, colour, outline, placement and mood: serif for solemn cards, brush script for
  brushed shouts, heavy rounded letters for comic ones. One font and size per kind of label within a group.
- Fill the space the Japanese filled: captions are read on a 320x240 television. Letters at least 10 px high.
- English must read as natural copy: trailer captions punchy, menu labels short and in full words, no abbreviations.
- Release dates and prices in trailers are translated (`Coming January 20, 2000`, `1,980 yen`).

## Check
- `python -X utf8 tools/gfx.py check <group>` prints OK.
- Read the sheet for your group zoomed in (crop and enlarge parts with PIL): every letter readable, nothing left of the
  Japanese, nothing cut off at an edge, no stray pixels.

## You may write only
`gfx/<group>.tsv`, `gfx/out/<group>/`, `tools/gfx_<group>.py`, scratch files under `work/gfx/`. Not `tools/gfx.py`, the
glossary or another group's files. No emulator, no build, no commit.

## Report (your final message)
Per group: rows drawn, rows kept and why, new terms (`JP<TAB>EN`), anything not solved, shared-code changes you need.
