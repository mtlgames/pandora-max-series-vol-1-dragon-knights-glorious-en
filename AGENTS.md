# Pandora Max Series Vol. 1: Dragon Knights Glorious (PS1) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: the SKILL.md in the folder `python tools/skill.py` prints). `python -X utf8 tools/skill.py <script.py> ...` runs a skill script. Read its SKILL.md before ROM, text or QA work; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Hooks:    `git config core.hooksPath tools/hooks` (once per clone)
- Tools:    `python -X utf8 tools/skill.py fetch_emu.py pcsx` (also `psx-bios`, `mkpsxiso`, `armips`, `xdelta3`; `--version` pins)
- Build:    `python -X utf8 tools/build.py` -> `build/dkg_en.bin` + `.cue` (checks the dump against `rom.sha1` first; `--identity` = no patches, must equal the dump)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Marker:   `python -X utf8 tools/marker_check.py` (builds `build/dkg_marker.cue`, boots, tours, checks `docs/boxes.tsv` and writes `work/marker/limits.tsv`). See `docs/re/marker.md`.
- Smoke:    `python -X utf8 tools/skill.py emu.py build/dkg_en.cue --out work/qa/smoke --frames 900 --smoke`
- States:   `python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv --rom build/dkg_en.cue --warp tools/debug/warp.lua --out work/states --debugger --jobs 4 --sav-cases "work/saves/test_*.mcd" --sav-route "1700 -;8 down;40 -;8 circle;240 -;8 circle;360 -;8 up;30 -;8 circle;120 -;8 circle;300 -" --sav-flag 0x800863D0=0x01`
- StrView:  `python -X utf8 tools/debug/strview.py --rom build/dkg_en.cue --script 01_00.DAT --start 20 --count 8 --out work/qa/strview`
- Release:  `python -X utf8 tools/release.py --version X.Y` (phase 9 adds it; never publish without the user)

## Paths
- Original disc: `rom/Pandora Max Series Vol. 1 - Dragon Knights Glorious (Japan).bin/.cue` (SLPS-02391; gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Unpacked, never edited: `work/disc/tree/` + `layout.xml` (`tools/build.py` makes it).
- Emulator: this repo's own PCSX-Redux QA fork qa-3 in `tools/pcsx/`, BIOS `tools/bios/scph5500.bin`; mkpsxiso 2.30, armips 0.11.0, xdelta3 3.1.0 beside it (gitignored; URLs in each `SOURCE.txt`).
- Savestates: `work/states/`. Saves: `work/saves/` (`tools/debug/save.py`, `save_layout.md`). Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Emulator runs queue for a machine-wide slot shared with other projects (8 at once): run them in the background, one long run rather than many short ones; don't raise `EMU_SLOTS`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
