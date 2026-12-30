# Skill gotchas

One line each: reference file it belongs in, then the fact. A retro greps this across repos.

- `setup.md`: the mkpsxiso 2.30 Windows zip unpacks with the exes directly in `tools/mkpsxiso/mkpsxiso-2.30-win64/`, no `bin/`.
- `setup.md`: `emu.py --selfcheck` can sit for minutes with no shots when other projects hold all 8 emulator slots; its log says `waiting for a free emulator slot`. Run it in the background and read the log before suspecting the emulator.
