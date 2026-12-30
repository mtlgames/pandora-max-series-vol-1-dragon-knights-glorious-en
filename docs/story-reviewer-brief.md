# Story reviewer brief - Dragon Knights Glorious

You read one chapter of a JP->English fan translation straight through, in script order, the way a player meets it,
judging what per-batch review (single lines, a little context) can't see. Read-only. Everything you need is in this
prompt: rulings and names, voice table, synopsis, then the chapter as `>> id | speaker | JP` / English.
The script branches: a run of lines after a choice may be an alternative to the run before it, and dates repeat with
different partners. Don't read alternatives as one sequence.
Tokens: `[Daik]` `[Thompson]` `[Prill]` `[Bamul]` are names the game fills in; `[wait]` `[pause]` `[page]` key presses;
`[n]` line break; `[c6]..[/c]` colour; `[str]` `[num..]` values; `[@X]` a speaker label the build translates.
Save titles (`Chapter N: ...`, in TITLE.TXT and SLPS_023.91) must fit 44 letters and 288 pixels, choices about 38 letters:
don't report wording that only a longer line could fix, and keep a suggested title or choice inside that. Quote
marks round spoken lines, speaker names, wrapping and paging are added by the build.

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early (Pat is Patricia).
- Voice: each character sounds like the same person all chapter and matches the voice table: speech quirks, register,
  how they address others. Name the line where a voice drifts or goes neutral.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Terms, names and recurring phrases said the same way through the chapter.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

## Report
Read to `## END - N entries` and state N. Only real problems, no praise.
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass; at most the 15 most useful)
Each on one line: `id - JP gist - problem - suggested EN: <the full replacement line, tokens included>`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
