# Skill gotchas

One line each: reference file it belongs in, then the fact. A retro greps this across repos.

- `setup.md`: the mkpsxiso 2.30 Windows zip unpacks with the exes directly in `tools/mkpsxiso/mkpsxiso-2.30-win64/`, no `bin/`.
- `setup.md`: `emu.py --selfcheck` can sit for minutes with no shots when other projects hold all 8 emulator slots; its log says `waiting for a free emulator slot`. Run it in the background and read the log before suspecting the emulator.
- `emulator-qa.md`: in PCSX-Redux `L.on_exec`, assigning `PCSX.getRegisters().pc = ...` on a `jal` instruction does not redirect the call; hook the return site and override `$v0` instead.
- `emulator-qa.md`: `sheet.py` does not accept `--glob`; pass explicit PNG file paths when filenames are not `f<frame>.png`.
- `pipeline.md`: a zero argument in a length-prefixed command cuts a C-string scan short. Bound extraction by the next pointer and track the payload end in the Lua viewer across page waits.
- `pipeline.md`: the standard label-table signature misses three headerless EVENT scripts in DATA.GRP. Scan the other DAT files too, including older caret-command variants.
