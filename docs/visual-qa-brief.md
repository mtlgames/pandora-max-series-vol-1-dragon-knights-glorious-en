# Visual-QA reviewer brief - Dragon Knights Glorious (PS1)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- Optional: the original ROM's sheets (`work/qa/tour_jp/`, same ids) and `glossary.md`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter, the sheet is too small: `issue`
  "unreadable at sheet scale", so it gets re-shot, rather than a guess at the text. Where text is small, zoom into it with
  `python -X utf8 tools/skill.py sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>/<your chunk>/crop.png` and read that. Keep every file you write in
  your chunk's own folder: parallel reviewers overwrote each other's helper scripts in a shared one.
- When something looks wrong, open the same id from `tour_jp/` (`sheet.py EN.png --compare JP.png`). If the
  original shows the same thing, it is the game's own behaviour: `ok`, with a note.
- Zoom into every Yes/No prompt, selection box, menu row and speech bubble: a few pixels of misalignment don't show
  at sheet scale. To measure one: `python -X utf8 tools/skill.py inkbox.py SHOT.png x,y,w,h`.

## Judge
An `issue` is any of:
- Japanese still visible (outside the burnt-in video frames of `RISUTORA.STR` where English subtitles are overlaid at the bottom);
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box where text belongs;
- layout a player reported after release, every one passed by sheet reviewers: a cursor or icon covering a letter;
  two choices joined on one line or under one cursor; a page whose first row is blank; text left over from the
  previous entry or screen (a name plate or line end not erased); a credits or list line cut at a page edge;
  Japanese pixels left beside English;
- a list whose entries open a detail view (mail, quest, item or card description, log page) with no opened entry
  on the sheet: the tour never showed that box, so nobody has checked it (`issue`: "detail view not toured");
- a name that differs from `glossary.md`.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`: a systematic defect is the most important kind to report.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink;
- a map or scene still loading after a warp;
- anything identical in the original Japanese sheet (e.g., original cursor positions, original frame art, `1980yen`, `Catch'`, `Information`, `Mini Games`, `ARBEIT`, `PROTECTIVE SHOP`, `BUSTED`);
- the *Risutora no Asa* FMV trailer (`RISUTORA.STR`) overlays English subtitles on the original video, so burnt-in Japanese inside the movie frame itself is expected (Decision D11) as long as readable English subtitles appear;
- credits composer names `FREDERIC CHOPIN` and `ERIK SATIE` (Decision D13) and save titles `Cute Food Thief` / `Off with Porche` (Decision D12);
- the protagonist's default name is `Daik` (family name `Thompson`); honorifics (`-san`, `-chan`, `-sama`, `-kun`) are intentionally kept (Decision D1);
- in the polishing and weapon-shop part-time jobs (`mini_polish`, `mini_shopjob`), the two controller buttons requested to mash are chosen randomly on each run, so EN and JP sheets legitimately show different buttons;
- the engine's `{big}` text emphasis (`RUB_Y.DAT`, e.g., `"beauty!"`) briefly zooms each letter in from 2x scale while typing out and settles to normal text once typed (matching the original game's pop-in animation);
- casino button labels (`BET`, `EXIT`, `FULL`, `DRAW`, `HIT`, `STAY`, `DOUBLE`, `SPLIT`) use the game's proportional ASCII font just like Poker and Slot, so they are naturally narrower than the original fullwidth Shift-JIS `ＢＥＴ`/`ＦＵＬＬ`;
- `stress_min_load` intentionally tests a 1-letter player name (`A`) and `0` gold; the original Japanese ROM cannot render the English-encoded name and shows a hatched fallback glyph on the JP twin;
- `stress_wide_load` intentionally tests the 8-wide stress player name `WWWWWWWW` (`Level 99`, `999:59:59`);
- in the game's proportional pixel font (`DKGFONT.BIN`), uppercase `V` has a narrow 2px flat base (e.g., `SAVE` is spelled S-A-V-E).

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
