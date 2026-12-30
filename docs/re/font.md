# Font and rendering engine

**Verified** by disassembling `SLPS_023.91` (`0x800231c4`, `0x80023398`, `0x800240fc..0x8002437c`), verifying 0 size
mismatches across all 5 font files, and rendering glyphs from `FONT.GRP/DKGFONT.BIN`.

## 1. No BIOS font calls

- **verified**: scanned `SLPS_023.91` (decompressed) and all 14 overlays in `OVERLAY.GRP` for PS1 BIOS `Krom2RawAdd`
  (`B0:51h` / `B0:53h`) calls -> **none**. All text uses the game's own font files.

## 2. Font files on disc

| Archive / File | Size | Glyphs | Metrics | Where loaded (verified) |
|---|---:|---:|---|---|
| `FONT.GRP/DKGFONT.BIN` | 124,936 | 2,001 | Variable width (`5..15` px × 16 px) | Main font: loaded by `SLPS_023.91` (`0x800178f4`, `0x80031000`) into font slot 0 (`0x8006c0ac`), plus `MAIN.DAT` & `STAFF.DAT` |
| `FONT.GRP/CHILLFNT.BIN` | 75,232 | 1,232 | Variable width (`5..15` px × 16 px) | Loaded by `SYSD.GRP/MAIN.DAT` & `TI02_00.DAT` (*Gocha Chiru* bonus episode) |
| `FONT.GRP/ROLLFONT.BIN` | 14,596 | 224 | Fixed `15×16` px | Loaded by `SYSD.GRP/STAFF.DAT` (ending credits roll) |
| `SYSDATA.GRP/FONT.BIN` | 211,408 | 3,296 | Fixed `15×16` px | Loaded by `OVERLAY/NAME.BIN` (`0x801cada9`, name entry screen) |
| `SYSDATA.GRP/FONT0.BIN` | 122,984 | 1,971 | Variable width | Unreferenced copy (no string ref in EXE/overlays/scripts) |
| `DKGT.BIN/DKGFONT.BIN`, `ROLLFONT.BIN` | 123,880 / 14,596 | — | Same format | `ROLLFONT.BIN` byte-identical to `FONT.GRP/ROLLFONT.BIN`; `DKGFONT.BIN` older copy |
| `DKGD.BIN/DKGFONT.BIN`, `FONT.BIN` | 124,520 / 208,080 | — | Same format | Older/local copies; `DKGD_O.BIN` uses TIM font packs `LIFONTA.FUS`, `LIFONTB.FUS`, `LaFONT.FUS` for trailer cards |
| `DKGM.BIN/DKGFONT.BIN` | 124,776 | — | Same format | Unreferenced copy |

## 3. Binary format (2-level Shift-JIS indexed, 2bpp proportional)

```
Lead table (offset 0, 8 bytes/entry, terminated by lead == 0x00):
  +0x00 u8   lead_byte        high byte of 16-bit char code (e.g. 0x21, 0x4C, 0x52, 0x81..0x9F)
  +0x01 u24  subtable_off     byte offset from file start to trail-byte table
  +0x04 u32  data_off         byte offset from file start to first glyph bitmap for this lead

Sub-table (at subtable_off, 4 bytes/entry, terminated by 00 00 00 00):
  +0x00 u8   trail_byte       low byte of 16-bit char code
  +0x01 u8   bitmap_width     glyph bitmap width in pixels (1..15); bitmap byte size = bitmap_width * 4
  +0x02 u8   advance_x        horizontal advance in pixels (VWF!)
  +0x03 u8   height_minus_1   glyph height minus 1 (always 0x0F -> 16 px tall)

Bitmap data (at data_off, concatenated tightly in sub-table order):
  bitmap_width * 16 pixels at 2bpp (LSB-first, row-major, no per-row padding -> bitmap_width * 4 bytes)
  Pixel values: 0 = transparent, 1 = dark outline/shadow, 2 = mid-tone, 3 = bright fill
```

- **Custom 2-byte non-SJIS glyphs** in `DKGFONT.BIN` / `CHILLFNT.BIN`:
  - `0x2121`: `!!` (13px), `0x213F`: `!?` (14px), `0x4C4C`: `LL` (13px), `0x5252`: `RR` (15px), and in `CHILLFNT.BIN` `0x5F5F`: `__` (15px).

## 4. Runtime lookup & rendering (`SLPS_023.91`)

- **8 font slots** live at `0x8006c0ac..0x8006c0cb` (`u32 font_ptrs[8]`). Slot 0 holds `DKGFONT.BIN`.
- **`0x80024328`**: reads 2 bytes `char = (s1[0] << 8) | s1[1]` and calls `0x800231c4(font_ptrs[slot], char, slot)`,
  falling back from `slot` down to `0` if not found; if missing in slot 0, returns a built-in fallback glyph at
  `0x8006a974`.
- **`0x80023f38`**: dispatches bytes `<= 0x20` to control-code handler `0x80023608`, and bytes `> 0x20` to glyph draw
  at `0x800240fc`.
- **`0x800240fc..0x80024244`**:
  - Advances string pointer `$s1` by 2 (`0x80024108: addiu $s1, $s1, 2`).
  - Checks vertical fit (`cursor_y + (height_minus_1 + 1) <= box_h`) and horizontal fit (`cursor_x + advance_x <= box_w`
    and `buf_x + advance_x <= vram_buf_w`); auto-wraps to next line at `0x8002421c` if exceeded.
  - Blits glyph into the window's RAM pixel canvas (`0x80023398`), then advances `cursor_x += advance_x + char_spacing`
    (`0x63($s0)`, default `1` px).

## 5. Implications for English (Phase 5)

- **The engine already has native pixel-accurate VWF!** Every glyph has independent `bitmap_width` and `advance_x`.
- Two clean options for English:
  1. **1-byte ASCII patch (~15 MIPS instructions)** at `0x80023f38`, `0x800240fc`, `0x80024328` (plus `0x80024050`
     kinsoku lookahead): treat `0x20..0x7E` as 1-byte glyphs (lookup `0x0020..0x007E` or `0x82xx` in `DKGFONT.BIN`,
     advance `$s1` by 1 instead of 2). Halves English string byte size and lets ASCII space `0x20` work natively.
  2. **2-byte fullwidth ASCII** (`0x8260..0x829A` + `0x8140` space) with proportional `bitmap_width`/`advance_x` in
     `DKGFONT.BIN` — zero code patch needed, though twice the byte length and needs `0x8140` narrowed for spaces.
- Option 1 (1-byte ASCII + native VWF) is strongly preferred unless any overlay has its own separate string-length
  reader (check `NAME.BIN` and `0x800238e0` number formatter in Phase 5).
