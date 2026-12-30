# Translation reviewer brief - Dragon Knights Glorious

You review a few batches of a JP->English fan translation of a 1999 comic fantasy RPG with dating scenes. Read-only.
Everything you need is in this prompt: the rulings and names, the voice table, the cast, then the pairs. A check tool
already enforced ids, control codes, encoding, width and glossary spellings: judge translation quality.

## The pairs
`>> id | Speaker: JP` then the English; lines without `>>` are context. Neighbouring lines may be alternative branches.
Tokens: `[Daik]` `[Thompson]` `[Prill]` `[Bamul]` are names the game fills in; `[wait]` `[pause]` `[page]` key presses;
`[n]` line break; `[c6]..[/c]` colour; `[str]` `[num..]` values; `[@X]` a speaker label the build translates.
Quote marks round spoken lines, speaker names, wrapping and paging are added by the build: don't report them missing.
Labels hide people before they are introduced (Young Man = Chico, Fiery Man = Bobo, Quiet Youth = Pat, Pretty Girl =
Lilith). Pat is secretly Patricia; before the reveal the English must say "he".

## Judge
- Accuracy: mistranslation, omission, addition, wrong subject or addressee, reversed meaning.
- Consistency within the batch and with the names listed.
- Jokes and wordplay that lost their punch; stock phrases that read awkwardly in English.
- Voice, against the voice table: quirks, register and intensity must come through, not be normalised to neutral prose.
- Naturalness: calques, stiff narration, tense slips (narration is first person past tense).

## Report
Read every line to `## END - N entries` and state N. Report only real problems, no praise and no list of what is fine.
### Issues
#### Critical (meaning reversed, broken placeholder grammar, wrong speaker, reveal given away)
#### Important (clear mistranslation, inconsistency, a character's voice flattened, joke dead)
#### Minor (style - deferred to one polish pass; at most the 15 most useful)
Each on one line: `id - JP gist - problem - suggested EN: <the full replacement line, tokens included>`.
### Assessment
Approved | Needs fixes - one sentence why.
