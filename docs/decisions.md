# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 are the owner's standing answers, given in the run prompt before work started.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-31 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first) |
| D2 | 2026-12-31 | Romanization source for names | official, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-31 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-31 | Abbreviations | engine work first (default), abbreviate | Skill default: engine work first; abbreviate only as a flagged last resort |
| D5 | 2026-12-31 | Graphics text left in Japanese | none (default), list | None: translate titles, menus, banners and cards. The original Japanese logo stays only if there is no official English version |
| D6 | 2026-12-31 | Specs and plans | need approval, pre-approved | Pre-approved; keep going through checkpoints |
| D7 | 2026-12-31 | Review agent | claude, codex, opencode, antigravity | codex, through the skill's `review_agent.py` |
| D8 | 2026-12-31 | Existing saves | use the user's, none | None provided; build the debug tool |
| D9 | 2026-12-31 | Names with no official or fan English (agent default under D2 and D6; the user may change any) | bare Hepburn (Daiku, Ririsu), Western spellings of the katakana | Western spellings: Daik Thompson (not "Dyke", a slur in English), Lilith, Bamul, Glicken. Chill follows the disc's own `CHILLFNT.BIN` |
| D10 | 2026-12-31 | Item notices (「X」を手に入れた) | "GET!", plain sentence | `Got "X"!`, `Received "X".`, `Bought "X".`, `Paid "30 gold".` |
| D11 | 2026-12-31 | Burnt-in Japanese in `RISUTORA.STR` (agent default under D5 and D6; the user may change it) | runtime subtitles, re-encoded movie (patch over 16 MB of game footage), leave Japanese | Runtime subtitles from `tbl/risutora_subs.tsv`, unless the game turns out never to play the movie ([fmv.md](re/fmv.md)) |
| D12 | 2026-12-31 | Save titles over the 288px box (agent default under D4; the user may change it) | "Farewell, Pvt. Ryan", drop the "Pretty Girl", reword the series | さらば is "Goodbye" in every Chapter 1 title, so `Goodbye, Private Ryan` keeps its parallel unabbreviated; 美少女は食い逃げ犯 is `Cute Food Thief`; `Off with Porche` stays ("Setting Out with Porche" is 323px) |
| D13 | 2026-12-31 | Composer credits, 150px box (agent default under D4) | initials, full middle names | FREDERIC CHOPIN and ERIK SATIE: the names they are known by, no initials |
