# Reverse-engineering notes

One file per subsystem (disc, archives, compression, exe/overlays, font, text, graphics, FMV). Mark every finding
with how far it is proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [disc.md](disc.md) | all 26 disc files, sizes, prior-work search, rebuild | verified |
| [archives.md](archives.md) | `.GRP`/`.BIN`, `ROTENTRY.BIN`, `DATALINKER_V1.00` `.PCK`, `.FUS`, `MMG.BIN`, `.MAG`, CP932 filenames | verified |
| [compression.md](compression.md) | Pandora Box 32-bit word-interleaved LZSS (`SLPS_023.91`, `.DIV`, `MMG.BIN`), MDEC BS `bpp=2` `.DIV` | verified |
| [exe.md](exe.md) | `SLPS_023.91` self-decompression, RAM map, 14 overlays at `0x801c9eb8`, key addresses, free space | verified |
| [font.md](font.md) | 2-level SJIS 2bpp proportional VWF font format (`DKGFONT.BIN` etc.), lookup & draw engine, no BIOS font | verified |
| [text.md](text.md) | Shift-JIS encoding, all 36 control codes, compiled script bytecode & string pools, EXE/overlay pointer tables & ranges | verified |
| [extraction.md](extraction.md) | Phase 4 corrections, tested pool boundaries, static slots, translation IDs and exclusions | verified by roundtrip |
| [marker.md](marker.md) | English renderer, EXE repacking, measured widths, special fonts and marker routes | cold-boot pen traces and screenshots |
| [graphics.md](graphics.md) | exhaustive graphics-text survey across 1,402 decoded images + OCR + contact sheets | verified (154 MDEC `.DIV` & `.MAG` to confirm in Phase 2/5 tour) |
| [fmv.md](fmv.md) | `PANDORA.STR`, `MOVSMP.STR`, `RISUTORA.STR` streams, burnt-in JP, `patchaudit.py` carry note | verified |
| [save_layout.md](../../tools/debug/save_layout.md) | PS1 `.mcd` container, `PandoraBox950Sys` payload, variable schema (`0x8006C238`), inventory & character offsets | verified |
