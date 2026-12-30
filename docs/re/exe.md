# Main executable (`SLPS_023.91`) and overlays (`OVERLAY.GRP`)

**Verified** by disassembling `SLPS_023.91` (`0x801374d8..0x8013771f`, `0x800183b8..0x80018454`, `0x80017d60..0x80017e5c`,
`0x80026d68`, `0x800278f0`) and matching 32/32 EXE-to-overlay `jal` targets to function prologues.

## 1. `SLPS_023.91` header and self-decompression

- On-disc PS-X EXE header:
  - Load address: `0x80100000`, text size `0x037800` (`0x80100000..0x80137800`), `PC0 = 0x801374d8`, `SP0 = 0x801ffff0`.
  - Bytes `0x0800..0x37cd7` (RAM `0x80100000..0x801374d7`): Pandora Box LZSS stream (see [compression.md](compression.md)).
  - Bytes `0x37cd8..0x37f1f` (RAM `0x801374d8..0x8013771f`): self-decompressor stub.
- Decompression target:
  - `a0 = 0x80100000` -> `a1 = 0x8000fff8`, length `0x074008` bytes (`0x8000fff8..0x80084000`).
  - `0x8000fff8` = `0x80010000`, `0x8000fffc` = `0x800183b8` (real `PC0`), then `jr *(u32*)0x8000fffc`.
- **armips base address** for the decompressed body (`SLPS_023.91.body.bin`, offset 0 = `0x80010000`): `.open BODY, 0x80010000`.

## 2. Runtime RAM map (verified from startup at `0x800183b8`)

| RAM range | Size | Purpose |
|---|---:|---|
| `0x80000000..0x8000FFFF` | 64 KB | PS1 kernel / BIOS |
| `0x80010000..0x80015A00` | ~22.5 KB | `.rdata` strings (menus, items, spells, enemies, chapter/ending titles, file paths) |
| `0x80016000..0x8006964B` | ~333 KB | Main `.text` code (Psy-Q libs + game engine, text engine `0x800231c4..0x80024884`, archive/CD `0x80027828..0x80028514`, script VM `0x8002c000..0x80037d00`) |
| `0x80069688..0x80069E87` | 2 KB | Overlay filename table (16 entries × `0x80` bytes) |
| `0x8006C0AC..0x8006C0CB` | 32 B | Active font pointer array (`font_ptrs[8]`; slot 0 = `DKGFONT.BIN`) |
| `0x8006C99C..0x8006C9DB` | 64 B | Memory card save title string (Shift-JIS) |
| `0x80078F48..0x80079C94` | 3.4 KB | 8 static string pointer tables (names, items, skills, enemies/titles, battle/level-up msgs) |
| `0x80079C94..0x8007AB50` | 3.8 KB | Recovery & memory-card message strings |
| `0x8007BBA8 / 0x8007BBAC` | 8 B | Psy-Q `_stacksize = 0x8000`, `_ramsize = 0x800000` (overridden by kernel/heap setup) |
| `0x80083780` | — | Global pointer `$gp` (`0x80018434`) |
| `0x8008379C..0x8008399E` | 514 B | `.sdata` short character/NPC name strings |
| `0x80083A80..0x80089EB7` | 25.6 KB | `.bss` zeroed at `0x800183b8..0x800183d8` (includes `0x80085960` = `ROTENTRY.BIN` pointer) |
| `0x80089EB8..0x801C9EB7` | ~1.25 MB | Dynamic heap (`malloc` at `0x80025850`; base saved at `0x80069e8c`, size at `0x80069e90`) |
| `0x801C9EB8..0x801E08EC` | ~90.5 KB | Active overlay slot (largest: `BATTLE.BIN`, `0x16a34` bytes) |
| `0x801F7FF0..0x801FFFF0` | 32 KB | Stack (`SP0 = 0x801ffff0`) |

## 3. Overlays (`OVERLAY.GRP`, 14 files)

- Loaded by `0x80026d68` -> `0x800278f0(path, 0x801c9eb8)` (dispatched from `0x80017d88` using the 16-entry table at
  `0x80069688`, stride `0x80`).
- **Exact load address (verified)**: file offset `0x0000` loads at **`0x801c9eb8`** (first 4 bytes = overlay ID `0x05..0x11`;
  code/rodata starts at `0x801c9ebc`). All 32 EXE->overlay `jal` targets land on exact MIPS `addiu $sp, -N` prologues
  under base `0x801c9eb8`.

| File | ID | Size | Text strings | Role |
|---|---:|---:|---:|---|
| `ADVMAIN.BIN` | 5 | 24,376 | 27 | Adventure / VN engine |
| `MOVE2D.BIN` | 6 | 33,236 | 0 | 2D town/dungeon exploration |
| `WLDMAIN.BIN` | 7 | 4 | 0 | Stub |
| `BJ.BIN` | 8 | 15,144 | 0 | Casino Blackjack minigame |
| `POKER.BIN` | 9 | 20,516 | 0 | Casino Poker minigame |
| `SLOT.BIN` | 10 | 14,620 | 0 | Casino Slot minigame |
| `BATTLE.BIN` | 11 | 92,724 | 20 | RPG battle engine |
| `MINI3D.BIN` | 12 | 43,664 | 15 | 3D labyrinth minigame |
| `DACT_O.BIN` | 13 | 9,824 | 0 | 100-Defeat action minigame |
| `DKGD_O.BIN` | 14 | 47,112 | 16 | Opening demo & Pandora Max preview trailers |
| `NAME.BIN` | 15 | 4,548 | 4 | Character name entry screen |
| `DKGT_O.BIN` | 16 | 28,543 | 12 | Title screen, Omake menu, credits, staff info |
| `SNDTEST.BIN` | 17 | 47,336 | 0 | Sound Test screen |
| `DKGM_O.BIN` | — | 0 | 0 | Empty / unused |

## 4. Key engine addresses (`SLPS_023.91`)

- `0x800178f4`, `0x80031000`: load `\FONT.GRP\Dkgfont.bin` into slot 0 (`0x8006c0ac`).
- `0x80017d88` / `0x80026d68`: load overlay to `0x801c9eb8`.
- `0x8001c1c8`: load `ROTENTRY.BIN` (pointer stored at `0x80085960`).
- `0x800231c4`: font glyph lookup `(font_ptr, u16_char, slot) -> (entry_ptr, bitmap_ptr)`.
- `0x80023398`: glyph bitmap blitter into window RAM canvas.
- `0x80023608`: text control-code dispatcher (36-entry jump table at `0x80023640`).
- `0x80023ef8..0x80024244`: main character-by-character text renderer (`0x80023f38` splits `<= 0x20` vs `> 0x20`;
  `0x800240fc` draws glyphs and advances `$s1 += 2`).
- `0x80024328`: multi-slot font lookup wrapper.
- `0x80025850`: `malloc`.
- `0x80027828`: `load_file_alloc(path)` (allocates via `0x80025850`, reads from `.GRP` via `0x80027d64` + `0x80028494`).
- `0x800278f0`: `load_file_to(path, dst_addr)`.
- `0x80027b84` / `0x80027d64`: `ROTENTRY.BIN` archive & member lookup.
- `0x8002f488..0x8002f724`: script VM thread dispatcher (`0x8007a328` jump table).
- `0x80030108`, `0x800301ac`, `0x8003024c`: load `TITLE.TXT`, `FILELIST.TXT`, `LABEL.TXT`.

## 5. Free space and expansion candidates

- **Disc space**: `DUMMY.BIN` is **31.75 MB** of zero padding at the end of the disc; every `.GRP`/`.BIN` archive can
  grow cleanly (updating `ROTENTRY.BIN` and shrinking/keeping `DUMMY.BIN` or extending the ISO via `mkpsxiso`).
- **Script files**: loaded dynamically into the ~1.25 MB heap (`0x80027828`), so growing script string pools has
  plenty of headroom (verify peak heap usage in Phase 5).
- **EXE code/text expansion**:
  - `SLPS_023.91` `.text`/`.data` ends at `0x80083a80` (with `0x80083a80..0x80084000` = 1,408 zero bytes in the
    decompressed image, which is the start of BSS).
  - For code hooks + relocated English EXE strings, the cleanest pattern is:
    1. Keep a small **hook/string arena** right after BSS (`0x80089eb8..0x80089eb8 + N`) by advancing the heap start
       constant at `0x800183f4..0x800183f8` (`0x80089eb8` -> `0x80089eb8 + N`) and decompressing/loading the extra
       `N` bytes at boot, **or**
    2. Reuse vacated Japanese string space in `0x80010028..0x800159aa` (22.9 KB — with 1-byte ASCII, English strings
       typically shrink or stay within ~23 KB!) + small hook stub in the unused `0x80015xxx` debug-string gap or
       post-BSS arena.
  - **Overlay expansion**: `0x801c9eb8 + max_size` (`0x801e08ec`) sits **96 KB below** the stack bottom (`0x801f7ff0`),
    giving ample room to append relocated English strings to the tail of any of the 6 text-bearing overlays (with
    zero risk to heap or stack; verify stack peak in Phase 5).
  - Never use unverified zero regions inside BSS without checking write watches across the scene tour.
