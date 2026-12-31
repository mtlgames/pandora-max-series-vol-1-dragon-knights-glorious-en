# Playtester brief - Pandora Max Series Vol. 1: Dragon Knights Glorious

You play a translated PS1 build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report
as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- ROM (`build/dkg_en.cue`), a session dir of your own (`work/playtest/<name>`), and a goal. Optional:
  `--sav` (a stage save; preferred, it survives rebuilds) or `--state` to start near the scene. A savestate from an
  older build can show stale or garbled text: when the first screens of a `--state` start look wrong, say so
  instead of filing them.
- Turn budget (default 60-80 calls). Stop at the goal or the budget, whichever comes first.
- Genre notes from this file's last section, and `glossary.md` for names.
- `docs/bugs.md` if it exists: known bugs. Don't report an open one again; do report a ticked one that is back.

## The loop
```
python -X utf8 tools/skill.py play.py SESSION --rom build/dkg_en.cue --bios tools/bios/scph5500.bin --wait 900
python -X utf8 tools/skill.py play.py SESSION circle                                # press Circle, wait 60 frames
python -X utf8 tools/skill.py play.py SESSION "right*45"                            # hold right 45 frames (walk)
python -X utf8 tools/skill.py play.py SESSION circle circle circle --gap 200 --every 60
python -X utf8 tools/skill.py play.py SESSION --back 2                              # undo 2 steps
```
Each call prints one PNG path. Read that PNG, then decide the next press. Never read a PNG in the same batch of tool
calls as the command that makes it. Buttons for PS1: `up down left right cross circle square triangle l1 r1 l2 r2 start select`.
- **One to four presses per call.** Batch presses only on a screen you understand (e.g. advancing a sequence of dialogue
  pages with `--every`); on a new screen, press once and look.
- **Typed text:** if a box is still filling, call again with `--wait 60`. A press while text types completes the page
  instead of advancing; check the next shot before pressing again.
- **Long dialogue and cutscenes:** batch `circle` presses with a `--gap` long enough for a page to type out (e.g.
  `--gap 180` or `200`), plus `--every 60` so no page goes unread (sheets of 12 frames each; read all of them). Size
  the batch to end inside the scene: extra presses run on into the next choice and pick its default.
- **`--back`** then a replay reuses step numbers and overwrites that step's shot: note an issue before undoing.
- **Stuck** (same screen 3 calls in a row after different inputs): try `cross`, `start`, `triangle`, then `--back`
  and take another path. Note it in the report if a real player would get stuck too.

## Watch for (each shot)
- Japanese left on screen (outside burnt-in video frames of `RISUTORA.STR`, which has English subtitles at the bottom);
- garbage or missing glyphs; text clipped by or spilling out of its box;
- a line cut mid-word, a page ending mid-sentence, an empty box where text belongs;
- English that reads wrong: typos, a name that differs from `glossary.md` (e.g. Daik Thompson, Prill, Chico, Pat,
  Bobo, Lilith, Billy, Michael, Tartos, Porche, Tina, Marian, Cliff, Gooriko, Bamul, Harkilias, Boheim, Kaglantes),
  a menu label that doesn't say what the option does, a choice whose answer doesn't match the question;
- freezes, black screens, a cursor that doesn't move, input that does nothing.

## Genre notes (Dragon Knights Glorious, PS1)
- **Confirm / advance dialogue:** `circle`. **Cancel / back:** `cross`. **Camp menu (in 2D dungeons):** `triangle`.
- **Title screen:** Wait ~1500-1700 frames from cold boot past logos/intro (`circle` or `start` skips intro logos once
  they finish). Title options: `New Game`, `Load Game`, `Extras`, `Options`.
- **Name entry:** At the start of New Game, after picking your name (or confirming default `Daik` / `Thompson`),
  `circle` picks a letter, `cross` deletes, `start` moves to/confirms Finish. Check both editing and the confirmed
  name appearing in subsequent dialogue!
- **Dialogue / ADV mode:** Visual-novel style with framed dialogue boxes at bottom and framed choice menus. Wait for
  pages to finish typing before pressing `circle`, or press `circle` once to complete typing and once more to advance.
- **World map (Ch. 2/3/4):** Move cursor between map locations with D-pad, `circle` to enter, `triangle` or `start`
  for menus/save if available.
- **2D Dungeons & Battles:** Move with D-pad, `triangle` opens the Camp menu (`Status`, `Skills`, `Equip`, `Items`,
  `Formation`). Battles are turn-based command menus (`Attack`, `Skills`, `Items`, `Defend`, `Flee`); pick targets
  with D-pad + `circle`.
- **Standing non-bugs (do not report):** honorifics (`-san`, `-chan`, `-sama`, `-kun`) are intentionally kept;
  `1980yen`, `Catch'`, `Information`, `Mini Games`, `ARBEIT`, `PROTECTIVE SHOP`, `BUSTED` are original English art;
  `RISUTORA.STR` overlays English subtitles on the original video; uppercase `V` in the pixel font has a narrow 2px base.

## Report
### Route
What you reached, steps used, last step number (so the controller can resume from `SESSION/NNNN.sstate`).
### Issues
Most severe first, one checklist line each (the controller files them with `play.py --export`):
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it
(`step 0038-0050` for a range). Severity: `blocker` (freeze, can't progress), `text` (Japanese, overflow, garbage,
wrong name), `wording` (reads badly, misleading).
### Notes
Controls and screens learned (which button confirms, how to open menus, etc.), for the next playtester.
