# Pandora Max Series Vol. 1: Dragon Knights Glorious — English Translation

Unofficial English fan translation of **Pandora Max Series Vol. 1: Dragon Knights Glorious** (PlayStation, Pandora Box,
1999, SLPS-02391): the source text, redrawn graphics, assembly hooks, and tools that build the xdelta3 patch.

This repository holds **no pre-patched ROMs or game data**; you need your own clean dump of the Japanese disc.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a memory
card save (`.mcd`) or savestate helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue & story (Chapters 1–4, 25 endings, Side Story *Billy's Youth*, bonus *Gocha Chill*) | Translated (100% — 0 leftover Japanese runs in `jp_check.py`) |
| Menus, items, skills, equipment, shops, battles, minigames, save/load, system messages | Translated (100%) |
| Name entry | Translated (full A–Z, a–z, 0–9, punctuation) |
| Graphics with text (title buttons, chapter cards, banners, shop windows, Extras icons, trailers) | Translated (238 redrawn images; original English art and main logo kept) |
| Credits | Translated |
| *Layoff Morning* (`RISUTORA.STR`) preview movie | English runtime subtitles overlaid on the original video |

Progress: [docs/status.md](docs/status.md).

## Supported base disc

- **Redump:** [Pandora Max Series Vol. 1 - Dragon Knights Glorious (Japan)](http://redump.org/disc/38890/) (`SLPS-02391`)
- **File:** `Pandora Max Series Vol. 1 - Dragon Knights Glorious (Japan).bin`
- **Size:** `196,349,664` bytes
- **CRC-32:** `75871740`
- **MD5:** `3fca8d945da7e1455f55699a2704026c`
- **SHA-1:** `9542d352a8b8bcc746e9d25afac61fa9ce6adc3e`

## Playing the patch

- Apply the `.xdelta` patch to your clean `.bin` image with [Delta Patcher](https://www.romhacking.net/utilities/704/)
  or `xdelta3`, and pair the patched `.bin` with a matching `.cue` sheet.
- **Cold boot required:** Do not load savestates from the Japanese disc or earlier patch versions; savestates retain
  stale code, VRAM, and text pointers.
- **Tested in:** PCSX-Redux (with Japanese `scph5500.bin` BIOS).

## Known issues & design notes

- **Existing Japanese saves:** Custom Japanese names stored in original Japanese saves will not render properly in the
  compact 9 px menu font (unused kanji cells were replaced with ASCII). Start a new game or use an English name.
- **Honorifics & naming:** Japanese honorifics (`-san`, `-chan`, `-sama`, `-kun`) are retained with Western name order
  (given name first). See [glossary.md](glossary.md) and [docs/decisions.md](docs/decisions.md).
- **Shortened save titles & composer credits:** A few save titles and classical music credits are trimmed slightly to
  fit fixed-width boxes (`Cute Food Thief`, `Off with Porche`, `FREDERIC CHOPIN`, `ERIK SATIE`).
- **Original English art:** Pre-existing English graphics (`1980yen`, `Catch'`, `Information`, `Mini Games`, `ARBEIT`,
  `PROTECTIVE SHOP`, `BUSTED`, main title logo) are kept untouched.
- **`RISUTORA.STR` trailer:** Uses a runtime English subtitle overlay rather than re-encoding the movie stream.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `gfx/` | Graphics-text manifests (`gfx/*.tsv`) and redrawn English PNGs (`gfx/out/`). |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, tour, `jp_check.py`, `release.py`. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |

## Build your own patched disc

Needs Windows, Python 3.12+, [mkpsxiso 2.30](https://github.com/Lameguy64/mkpsxiso/releases/tag/v2.30) unpacked to
`tools/mkpsxiso/mkpsxiso-2.30-win64/`, [armips 0.11.0](https://github.com/Kingcom/armips) in `tools/armips/`,
and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/pandora-max-series-vol-1-dragon-knights-glorious-en
cd pandora-max-series-vol-1-dragon-knights-glorious-en
# copy your dump (.bin and .cue) to rom/, named "Pandora Max Series Vol. 1 - Dragon Knights Glorious (Japan)"
#   (.bin: 196349664 bytes, SHA-1 9542d352a8b8bcc746e9d25afac61fa9ce6adc3e; the build refuses any other dump)
python -X utf8 tools/build.py                          # -> build/dkg_en.bin + .cue
python -X utf8 tools/check.py                          # tests + text lint + graphics check
python -X utf8 tools/release.py --version 1.0          # full release gate + xdelta3 patch + zip
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence & credits

Tools and English translation: MIT. Fonts are MIT / SIL OFL / Apache 2.0 (see [docs/fonts.md](docs/fonts.md)).
The original Japanese text in `script/` is Pandora Box's and is included only so the translation can be checked against
it. Dragon Knights Glorious is (c) Pandora Box; this project is unofficial and not affiliated with them. Do not share
patched discs.

The translation was made with extensive AI assistance (Claude by Anthropic, Codex by OpenAI, Gemini by Google).
Corrections are very welcome.
