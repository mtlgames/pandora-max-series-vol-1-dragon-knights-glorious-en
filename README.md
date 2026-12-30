# Pandora Max Series Vol. 1: Dragon Knights Glorious English translation

Unofficial English fan translation of **Pandora Max Series Vol. 1: Dragon Knights Glorious** (PlayStation, Pandora Box,
1999, SLPS-02391): the source text and tools that build the patch.

**Work in progress: there is no patch to play yet.** This repository holds no game data you can play; you need your own
dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue / story | Not started |
| Menus, items, skills, system messages | Not started |
| Graphics with text | Not started (the title logo is already in English) |

Progress: [docs/status.md](docs/status.md).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched disc

Needs Windows, Python 3.12+, [mkpsxiso 2.30](https://github.com/Lameguy64/mkpsxiso/releases/tag/v2.30) unpacked to
`tools/mkpsxiso/mkpsxiso-2.30-win64/`, and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/pandora-max-series-vol-1-dragon-knights-glorious-en
cd pandora-max-series-vol-1-dragon-knights-glorious-en
# copy your dump (.bin and .cue) to rom/, named "Pandora Max Series Vol. 1 - Dragon Knights Glorious (Japan)"
#   (.bin: 196349664 bytes, SHA-1 9542d352a8b8bcc746e9d25afac61fa9ce6adc3e; the build refuses any other dump)
python -X utf8 tools/build.py                          # -> build/dkg_en.bin + .cue
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Pandora Box's and is included only so
the translation can be checked against it. Dragon Knights Glorious is (c) Pandora Box; this project is not affiliated
with them. Do not share patched discs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
