# Skill gotchas

One line each: reference file it belongs in, then the fact. A retro greps this across repos.

- `setup.md`: the mkpsxiso 2.30 Windows zip unpacks with the exes directly in `tools/mkpsxiso/mkpsxiso-2.30-win64/`, no `bin/`.
- `setup.md`: `emu.py --selfcheck` can sit for minutes with no shots when other projects hold all 8 emulator slots; its log says `waiting for a free emulator slot`. Run it in the background and read the log before suspecting the emulator.
- `emulator-qa.md`: in PCSX-Redux `L.on_exec`, assigning `PCSX.getRegisters().pc = ...` on a `jal` instruction does not redirect the call; hook the return site and override `$v0` instead.
- `emulator-qa.md`: `sheet.py` does not accept `--glob`; pass explicit PNG file paths when filenames are not `f<frame>.png`.
- `pipeline.md`: a zero argument in a length-prefixed command cuts a C-string scan short. Bound extraction by the next pointer and track the payload end in the Lua viewer across page waits.
- `pipeline.md`: the standard label-table signature misses three headerless EVENT scripts in DATA.GRP. Scan the other DAT files too, including older caret-command variants.
- `platform-ps1.md`: trace the font pointer at draw time. Slots FF and FE are negative indices into resident fonts, and the maze replaces slot zero from ETC.MAG after its opening animation.
- `pipeline.md`: ADVMAIN copies a two-byte shop separator into a formatted list. Padding a one-byte replacement with NUL cut off every quantity and all prices after the first.
- `emulator-qa.md`: a viewer that bypasses the game's input handler can resume at the previous page's pen. Trace the first and last glyph of each line and issue an explicit clear for the page stress test.
- `pipeline.md`: a key-press command that keeps the line going ({pause}) must hand the wrap the pixels already used, and its leading space. Lint passed 685 over-width lines because the wrap measured its own pieces; measure the finished markup, cut where the engine starts a line.
- `translation.md`: `qa_gate.py init` keeps passes in `manifest.tsv.ok` by content hash, so one wrong blanket `fixed` file keeps passing unchanged chapters. Redo a story round with `--new-round`.
- `graphics.md`: compare the redrawn PNG with the original outside the rects, not only the encoded image: the palette hid seven changed pixels.
- platform-ps1.md: a game can initialise its heap twice (libc and its own allocator); move both past any strings added after .bss.
- platform-ps1.md: keep relocated strings 4-byte aligned; odd addresses broke name drawing.
- `emulator-qa.md`: equipping out-of-range item IDs in a battle warp can trigger status ailments (confusion) that infinite-loop when zero enemies are spawned; copy valid equipment IDs from a real game-written save.
- `pipeline.md`: `xdelta3 -9` can emit a VCDIFF RUN opcode for a moved sector dominated by one non-zero fill byte (`1,780/2,048` bytes of `0xC0`, just under `patchaudit.py`'s 7/8 `filler()` threshold), causing `patchaudit.py` to flag that single sector as carried verbatim; `-6` copies it from the source cleanly with almost identical patch size.
