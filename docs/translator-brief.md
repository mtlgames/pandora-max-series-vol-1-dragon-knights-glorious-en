# Translator brief - Dragon Knights Glorious (PS1, 1999)

You translate part of the Japanese script of Dragon Knights Glorious into English for a fan patch. A comic fantasy
adventure with dating and RPG battles: 15-year-old hero [Daik] tries to join the Dragon Knights with four misfits.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself: no subagents, no machine translation, no scripts that generate text.
Read files over ~4 KB in parts (Read with offset/limit, about 40 lines at a time for batches); a whole read of a big
file may come back cut. Write scratch files only to work/tl/.

## Read first
1. `docs/style-reference.md` - character voices and example pairs. Match these voices.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch (full table, with rulings at the top: `glossary.md`).
3. `docs/synopsis.md` - "Who is who" and the part your scripts belong to. Never give away early that Pat is Patricia.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>form<TAB>limit<TAB>Japanese`. Rows are in file order, which is mostly story order; branches follow
each other, so neighbouring rows may be alternatives.
- form `dialogue`, `narration`, `bonus`: flowing text. The build wraps, pages, adds quote marks, speaker name and
  typing pauses. Write each as one natural paragraph. limit `~150` is the comfortable length in letters: up to ~20%
  over is fine, much longer only if the meaning needs it.
- form `framed_choice`, `list`, `menu`, `exam`, `prompt`, `bag`, `location`, `notice`: one line, limit `27/line` in letters.
  Choices are what the player picks: short, natural, consistent with the scene. `notice` boxes report an event.
- `inventory`, `attack_list`, `detail`, `battle_log`, `status` ...: item and skill names, descriptions, battle and menu text.
  An item, its description and its mentions elsewhere must agree.
- limit `30 bytes`: a debug message; keep it that short, `%d` included.
- An entry can be a fragment: speech that continues in the next row (no closing), or the end of a line begun before.
  Make the pieces read in sequence.
- For quiz rows (SHIKENxx) keep right and wrong answers equally plausible; translate jokes as jokes.

## Tokens - copy exactly
- `[Daik]` `[Thompson]` `[Prill]` `[Bamul]`: names the game fills in. Copy; `[Daik]`さん -> `[Daik]-san`.
  A blank where a name should be never happens: if the Japanese has the token, the English has it.
- `[str]`, `[num02]`, `[dec22]`, `[zer01]`: values the game fills in, in this order. Keep the order of these tokens.
  No a/an before them and nothing glued on (no "[num02]th").
- `[wait]`: key press, box cleared. `[pause]`: key press, text goes on in the same line (a beat before a punchline).
  Keep each, in the same place in the flow. Put a space after `[pause]` where the sentence needs one.
- `[page]`: key press, then a new line. Put it between sentences where a beat helps, or leave it out: the build pages.
- `[n]`: line break. In flowing text use it only where a break has meaning (a list, a poem, a sign).
- `[c6]...[/c]`: coloured words. Colour the matching English words. `[big]...[small]`: large shouting.
- `[@X]`: speaker label inside an entry. Copy it exactly, Japanese included, without spaces around it.
- `{...}`: engine commands in menus. Copy exactly, in order; `{xy:..}` moves the cursor, so each piece is its own label.
Quotation marks at the very start or end of a spoken entry are added by the build when the input shows none.
Where the input shows 「 」 write "...".

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--`, `~`. The symbols
○×△□☆★♥♪ may stay. No tabs or line breaks inside an entry. Fullwidth letters and digits become ASCII.
A silent line (`……`) is `...`.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
Dry-run one line with `python -X utf8 tools/batches.py fit "text" --id <id>`.
If the glossary check is wrong for a line (a term used in another sense), reword so it holds, or report it as UNSURE.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- Keep the speaker audible. JP register markers carry voice and must turn into English devices, not vanish (see the
  voice table). A line any speaker could have said is a mistake.
- Japanese leaves out subjects: work out who does what from the neighbours before writing "I", "you" or "he".
- Narration is the hero's, first person past tense, unless it is clearly his thought in the moment.
- Honorifics stay after names: -san, -kun, -chan, -sama. 先輩, 教官, 隊長 are "senior", "Instructor", "Captain".
  お父さん/お兄さん etc. are translated.
- Stretched sounds stay stretched at about half the length. Give sound effects an English form ("Whoosh!", "Bzzzt!").
- Names and terms exactly as in the glossary. No abbreviations. If a one-line field can't hold the meaning, rephrase;
  if it still can't, keep the meaning and report `LONG: id`.
- ・・・ and … are `...`, ！？ is `!?`, 〜 and long dashes become stretched letters or `--`.

## Mistakes reviewers found in earlier batches
- A counter that can be 1: "[dec22] orders" reads "1 orders". Phrase it so any number works ("Orders right: [dec22]").
- Clipped or headline English in titles and labels ("Monster King Is Here"). Write what an English game would print.
- Calques that name the action literally ("closes the eyes", "lazy air", "sweeps the feet"). Say what happens.
- Jokes and made-up exclamations left in romaji. Give them an English joke.
- Dropping a detail to fit. Rephrase the whole line first.

## Recurring phrases already set
- Notices: `Set down "X".`, `Gave "X".`, `Received "X".`, `Got "X"!`
- Lilith: 少年 to the hero = "kid"; her ファイト！ = "Go, go, go!"; 例の物 = "the usual items". Tartos: 腰抜け = "gutless wonders".
- 食堂 at the Dragon Knights = "mess hall".

## Consistency
Never edit `glossary.md` or `tools/`. For a recurring name or term not in it, pick a form, use it consistently, and
report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
