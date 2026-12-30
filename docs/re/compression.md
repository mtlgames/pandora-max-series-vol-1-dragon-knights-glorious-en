# Compression

## 1. Pandora Box 32-bit word-interleaved LZSS

**Verified** by disassembling the `SLPS_023.91` self-decompressor stub (`0x80137500..0x8013771f`), decompressing
`SLPS_023.91` to the exact byte (`0x374d8` -> `0x74008`), decompressing 746+ `.DIV` graphics (pixel-verified on
`N801.DIV`, `N810.DIV`, `N019.DIV`, `N-827.DIV`, `N-828.DIV`), and decompressing all 46 `.TIM` entries in
`MMG.BIN/{BJ,SL,PK}.BIN`.

### Stream format

- `0x00`: `u32 out_len` (uncompressed size in bytes).
- Remaining input is consumed in 32-bit little-endian words on demand by three independent sub-buffers:
  - **Bitstream (`v0`, `v1`)**: refilled with `u32` whenever `v1 == 0` (`v1 = 32`), consumed **MSB-first**.
  - **Byte buffer (`t6`, `t7`)**: refilled with `u32` whenever `t7 == 0` (`t7 = 4`), consumed **LSB-first** (`t6 & 0xFF; t6 >>= 8`).
  - **Halfword buffer (`t8`, `t9`)**: refilled with `u32` whenever `t9 == 0` (`t9 = 2`), consumed **LSB-first** (`t8 & 0xFFFF; t8 >>= 16`).

### Decoding loop (while `rem > 0`)

1. Read 1 bit:
   - **`0` (literal)**: pop 1 byte from byte buffer, emit, `rem -= 1`.
   - **`1` (match)**: read 1 more bit:
     - **`0` (short match)**: pop byte `b` from byte buffer; `disp = b - 256` (`-256..-1`). Read 2 bits `t0`:
       - if `t0 < 3`: `length = t0 + 2` (`2..4`).
       - if `t0 == 3`: `length = 5`, then read extended length.
     - **`1` (long match)**: pop halfword `h` from halfword buffer; `lf = (h >> 13) & 7`, `disp = (h | 0xE000) - 0x10000` (`-8192..-1`).
       - if `lf < 7`: `length = lf + 3` (`3..9`).
       - if `lf == 7`: `length = 10`, then read extended length.
2. **Extended length**: count leading `1` bits until a `0` bit (`n = count_ones`). If `n > 0`, read `n` bits `val`
   and add `1 + val` to `length`.
3. **Copy**: `rem -= length`; copy `length` bytes from `out[len(out) + disp]` (byte-by-byte, supporting overlap /
   `disp == -1` RLE).

### Where it is used

- `SLPS_023.91` main executable (`0x800..0x37cd8` -> `0x74008` bytes at `0x8000fff8`).
- `.DIV` 4bpp (`bpp=0`) and 8bpp (`bpp=1`) image parts across `GRAPH.GRP`, `DATA.GRP/*.PCK`, `BTL_BG.GRP`,
  `BTL_EG.GRP`, `SYSG.GRP`, `MINI3D.GRP`. (Uncompressed `.DIV` parts exist too, e.g. `WINDOW00.DIV`, where the
  part's byte span equals raw pixel size.)
- `MMG.BIN/{BJ,SL,PK}.BIN` compressed `.TIM` entries (46 images).

### Recompression notes

- A greedy encoder emitting valid 32-bit word-interleaved streams is straightforward: maintain pending 32-bit slots
  for bitstream, byte buffer, and halfword buffer, reserving their output word index in the stream the instant a
  buffer becomes empty (matching the exact refill order of the decoder).
- Note: `.DIV` also accepts uncompressed raw parts (verified in `WINDOW00.DIV`), and `SLPS_023.91` can either be
  recompressed with the stub or loaded uncompressed directly at `0x80010000` (`PC0=0x800183b8`) if `0x8000fff8` is
  never read after boot (to be verified in Phase 5 if uncompressed EXE is desired).

## 2. `.DIV` 16bpp MDEC BS frames (`bpp=2`)

- 154 `.DIV` files in `GRAPH.GRP` (143 `B*.DIV` backgrounds + `TITLE.DIV`, `WM000.DIV`, `ETC000..002.DIV`,
  `LB_06.DIV`, `LC07..08.DIV`, `N502/503/508.DIV`) plus 5 unique `.DIV` files in `DATA.GRP/*.PCK` have `bpp=2`.
- Each part contains a standard PS1 MDEC BS (JPEG-like) bitstream (`0x3800` version header, qscale, macroblock VLC)
  decoded via the PS1 MDEC hardware.
