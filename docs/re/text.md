# Text encoding, control codes, pointers, and ranges

For the verified phase 4 counts and ranges, use [extraction.md](extraction.md). The early survey below
split some strings at zero-valued arguments and missed three headerless events.

**Verified** by disassembling `SLPS_023.91` (`0x80023608..0x800242c0`), decoding real in-game strings (including the
opening dialogue `SYSD.GRP/01_00.DAT @ 0x8bf9` matching `work/qa/recon_tour/sheet_2.png`), and scanning all 123
compiled scripts, `SLPS_023.91`, and all 14 overlays.

## 1. Encoding

- Standard **Shift-JIS (CP932)**, 2 bytes per character, NUL (`0x00`) terminated.
- 5 custom 2-byte non-SJIS font codes in `DKGFONT.BIN`/`CHILLFNT.BIN`: `0x2121` (`!!`), `0x213F` (`!?`), `0x4C4C`
  (`LL`), `0x5252` (`RR`), `0x5F5F` (`__`).
- Bytes `0x01..0x20` open a **text control code** (`0x80023f38`). Note: ASCII `0x20` currently falls into the control
  code branch (`<= 0x20`), not character draw (`> 0x20`).

## 2. Text control codes (all 36 verified from jump table `0x80023640`)

Format: `<len_byte> <opcode> [args...]`, where `<len_byte>` = `1 + arg_bytes` (the engine skips `<len_byte>` at
`0x80023610` and dispatches on `<opcode>` `0x00..0x23`). Empirical counts are across all 123 unique compiled scripts.

| Sequence | Args | Script count | Meaning (verified in `SLPS_023.91`) |
|---|---:|---:|---|
| `01 00` | 0 | 0 | Set skip-next-kinsoku flag (`0x43($s0) = 1`) |
| `02 01 <n>` | 1 | 59,288 | **Keep-together / kinsoku** (`0x80024050`): measures next `n+1` glyphs; wraps before them if they exceed line width |
| `01 02` | 0 | 4,553 | Keep-together of 2 glyphs (`n=1`; used before `「`) |
| `01 03` | 0 | 4,523 | **Push left margin** (`indent_stack[sp++] = left_margin; left_margin = cursor_x`; hanging indent after `「`) |
| `01 04` | 0 | 4,534 | **Pop left margin** (`left_margin = indent_stack[--sp]`; after `」`) |
| `01 05` | 0 | 3,485 | **Page wait** (button prompt, state `0x83`) |
| `01 06` | 0 | 6,359 | **Message-end wait + clear** (button prompt, state `0x84`) |
| `01 07` | 0 | 18,067 | **Newline** (no-op if cursor is already at left margin) |
| `01 08` | 0 | 39 | **Clear window** and reset cursor to `(left_margin, 0)` |
| `01 09` | 0 | 1,168 | **Pause / end state** (`0x54($s0) = 0x82`) |
| `01 0A` | 0 | 0 | Set flag bit `0x40` on `0x54($s0)` |
| `01 0B` | 0 | 28,515 | **Delay tick** (reloads frame delay from `0x8006a968[speed]`) |
| `02 0C <c>` | 1 | 2,186 | **Set text colour** (`0x7F` = restore default `7`) |
| `02 0D <f>` | 1 | 64 | **Set font slot** (`0x7F` = restore default `0`; `0xFF` used internally for numeric formatting) |
| `02 0E <s>` | 1 | 57,175 | **Set typing speed** (`0x7F` = restore default) |
| `02 0F <k>` | 1 | 3,133 | **Set char spacing** in px (`0x7F` = restore default `1`) |
| `02 10 <l>` | 1 | 169 | **Set line spacing** in px (`0x7F` = restore default `8`) |
| `01 11` / `01 12` | 0 | 0 | Set / clear style bit 0 (`0x4c($s0)`) |
| `01 13` / `01 14` | 0 | 16 / 16 | Set / clear style bit 2 (**2× big/bold text**, e.g. `起きーーーーーっ！！！！`) |
| `01 15` / `01 16` | 0 | 0 | Set / clear style bit 3 (`0x4c($s0)`) |
| `02 17 <d>` | 1 | 34 | Format decimal vararg (`0x18($s0)`), space-padded (`0x8140`) to `<d>` fullwidth digits |
| `02 18 <d>` | 1 | 109 | Format decimal vararg, zero-padded (`0x824F`) to `<d>` fullwidth digits |
| `03 19 <x> <y>` | 2 | (overlays) | **Set cursor position** `(x:u8, y:u8)` (used in `MINI3D.BIN`, `DKGT_O.BIN`) |
| `05 1A <x16> <y16>` | 4 | 0 | **Set cursor position** `(x:u16, y:u16)` |
| `02 1B <id>` | 1 | 571 | **Insert character given name** (`name_table[id*2]` at `0x80078fd8`) |
| `01 1C` | 0 | 0 | Insert character given name (`name_table[vararg*2]`) |
| `02 1D <id>` | 1 | 95 | **Insert character surname** (`name_table[id*2 + 1]` at `0x80078fd8`) |
| `01 1E` | 0 | 0 | Insert character surname (`name_table[vararg*2 + 1]`) |
| `01 1F` | 0 | 133 | **Insert string pointer** from varargs (`0x18($s0)`) |
| `02 20 <dx>` | 1 | 0 | Relative horizontal cursor shift `cursor_x += (s8)dx` |
| `02 21 <dy>` | 1 | 0 | Vertical window scroll by `(s8)dy` |
| `02 22 <arg>` | 1 | 161 | Format decimal vararg, auto-width (NOTE: `0x80023800` writes computed digit count into `<arg>` in RAM!) |
| `02 23 <d>` | 1 | 0 | Format hex vararg, zero-padded to `<d>` fullwidth hex chars (`0x8006a9f8`) |

- List rows expand `02 1B <id>` too, though no Japanese row uses it: with the hero renamed, `06_00.DAT`'s name-change and
  character lists drew the new name (`tools/debug/listname.lua`, shots in `work/qa/listname_a` and `_b`).
- Note on `02 01 <n>`: `0x02 0x01 <n>` is Japanese word-wrap glue (`59,288` occurrences). In English, we can omit
  `02 01` and wrap cleanly at word boundaries (or emit `02 01` only where needed); note that 4 rare script lines had
  malformed/unusual bytes (`01 01`, `09 02`, `09 81`, `03 be`) — inspect and handle cleanly in Phase 4's extractor.

## 3. Compiled script format (`SYSD.GRP` + `DATA.GRP`)

All **120** `.DAT`/`.WDT` scripts in `SYSD.GRP` plus **3** loose scripts in `DATA.GRP` (`WORLDMAP.DAT`, `HARUKI_2.DAT`,
`HARUKI_3.DAT`) and **5** duplicate `.WDT` files inside `DATA.GRP/*.PCK` (`HARUKI_2/3.WDT`, `D_HOLY/2/3.WDT`) share
one layout:

```
0x0000          u32   label_table_off   file offset of the 32-byte label table
0x0004..0x000F  u8[12]                  uninitialized compiler buffer padding (unused)
0x0010..pool-1  u8[]  bytecode          VM instructions; relative branches use signed s32 offsets (0x06 <s32>)
pool..lbl-1     u8[]  string_pool       NUL-terminated strings (file paths, label names, dialogue, choices)
lbl..EOF-4      Label[N] (32 bytes ea): char name[25] (NUL-term + pad), u8 0x02, u8 0x00, u8 0x01, u32 bytecode_off
EOF-4..EOF      u32   0x00000000        end-of-table sentinel
```

- **String pointer format in bytecode (verified on `01_00.DAT`)**: opcode argument tag `0x03` followed by a **32-bit
  little-endian file offset** (`0x03 <u32 file_off>`) pointing directly into `string_pool` (e.g. `01_00.DAT @ 0x0b9e`:
  `03 f9 8b 00 00` -> `0x08bf9` `"妖精：..."`).
- Because bytecode sits *before* `string_pool` and internal jumps are relative, expanding `string_pool` only requires
  rewriting `0x03 <u32>` string offsets and `u32 label_table_off` at `0x0000` (and keeping file paths/label strings
  intact).
- **Volume** (phase 4): 26,607 pointed records across 123 scripts, including 10,414 rendered text strings,
  2,449 control-only records and 93 save-title keys. The three headerless events have their own format.

## 4. Complete text range inventory

| Source | Address / File | Strings | Pointer / Reference format | Contents |
|---|---|---:|---|---|
| `SYSD.GRP` | 120 compiled `.DAT`/`.WDT` | ~13,800 JP | Bytecode `0x03 <u32 file_off>` | Main chapters (`01_00..06_00`), dungeons (`D0_A..D0_J`), 2D maps (`MF000..MF075`), shops/arbeit/exams/puzzles, `MAIN.DAT`, `STAFF.DAT`, `TI02_00.DAT` (Gocha Chiru), `RUB_Y.DAT`, `SISYA_Y.DAT` |
| `SYSD.GRP` | `TITLE.TXT` (3,331 B) | ~102 lines | Plain CRLF Shift-JIS text (read at `0x80030108`) | Chapter & ending save-slot titles |
| `SYSD.GRP` | `LABEL.TXT` (828 B), `FILELIST.TXT` (5,032 B) | — | Plain CRLF text (`0x800301ac`/`0x8003024c`) | Internal debug/script index (verify if player-visible; keep paths/labels intact) |
| `DATA.GRP` | `WORLDMAP.DAT`, `HARUKI_2.DAT`, `HARUKI_3.DAT` + 5 `.WDT` in `.PCK` | ~160 JP | Bytecode `0x03 <u32 file_off>` | World map & region scripts (update `.PCK` duplicates alongside `SYSD.GRP`) |
| `SLPS_023.91` | `0x80010028..0x800159aa` (`.rdata`, 22.9 KB) | 605+ | 8 pointer tables at `0x80078f48..0x80079b4c` + direct `lui/addiu` | Party/character names, menus, 140 items + descs (`0x80079068`), 98 skills/spells + descs (`0x800794f0`), enemies + chapter/ending titles + battle msgs (`0x80079838`, `0x80079b20`), system/debug msgs |
| `SLPS_023.91` | `0x8006c99c..0x8006c9dc` (64 B) | 1 | Fixed 64-byte Shift-JIS PS1 memcard header title | `ドラゴンナイツグロリアス　...　０` |
| `SLPS_023.91` | `0x80079c94..0x80079d84` (240 B) | 10 | Pointer tables `0x80079c60` (3) & `0x80079c78` (7) | HP/TP recovery & level-up stat-up messages |
| `SLPS_023.91` | `0x8007a745..0x8007ab50` (1,035 B) | 18 | Direct `lui/addiu` code refs | Memory card check/format/save/load prompts |
| `SLPS_023.91` | `0x8008379c..0x8008399e` (`.sdata`, 514 B) | 43 | Pointer tables `0x80078f48` & `0x80078fd8` (`$gp`-near) | Short character/NPC names (`ダイク`, `プリル`, `チコ`, `パット`, `ボーボ`, `リリス`, etc.) |
| `OVERLAY/ADVMAIN.BIN` | file `0x00004..0x00d8a` | 27 | `lui/addiu` + pointer tables (base `0x801c9eb8`) | Adventure system/partner strings |
| `OVERLAY/BATTLE.BIN` | file `0x1107f..0x11840` | 20 | `lui/addiu` (base `0x801c9eb8`) | Battle victory, EXP/gold/drop, level-up messages |
| `OVERLAY/DKGD_O.BIN` | file `0x00160..0x0133c` | 16 | `lui/addiu` (base `0x801c9eb8`) | *Catch! Kimochi Sensation* trailer dialogue |
| `OVERLAY/DKGT_O.BIN` | file `0x001d0..0x01358` | 12 | `lui/addiu` (base `0x801c9eb8`) | Pandora Max staff message & ending credits |
| `OVERLAY/MINI3D.BIN` | file `0x00257..0x0047a` | 15 | `lui/addiu` (base `0x801c9eb8`) | 3D labyrinth minigame HUD (`ギブアップ`, `ヘルプ`, `マーク`, `実行`, `取消`) |
| `OVERLAY/NAME.BIN` | file `0x00c80..0x00edd` | 4 | `lui/addiu` (base `0x801c9eb8`) | Name-entry character grid + confirmation prompts |
| `SOUND00.GRP` | 4 `.TXT` files (`ごちゃ~1.TXT` ×2, `告BGM.TXT`, `YSELIST.TXT`) | — | Unreferenced dev sound lists | Not displayed in-game (do not translate) |

- **Note on save files**: character names (at least protagonist `ダイク`, renamed via `NAME.BIN`) are stored in save
  files; Phase 2's save-layout RE will map their exact offset and checksum.
