# Archives and containers

All formats below are **verified** by binary parsing across every file on disc and by disassembling the archive
lookup routines in `SLPS_023.91` (`0x80027b84`, `0x80027d64`).

## 1. `.GRP` / `.BIN` archive format

All 20 archive files (`OVERLAY.GRP`, `SYSDATA.GRP`, `FONT.GRP`, `DATA.GRP`, `SYSG.GRP`, `GRAPH.GRP`, `SYSD.GRP`,
`SOUND00.GRP`, `SISOUND.GRP`, `BTL_BG.GRP`, `BTL_EFC.GRP`, `BTL_EG.GRP`, `BTL_SND.GRP`, `DKGT.BIN`, `DKGG.BIN`,
`DKGD.BIN`, `MINI3D.GRP`, `DACT.BIN`, `DKGM.BIN`, `MMG.BIN`) share one identical container layout:

```
0x00  u32  dir_size    total byte length of this header (entries + NUL-terminated filenames)
0x04  u32  file_count  number of files
0x08  Entry[file_count] (12 bytes each):
        +0x00 u16  name_off     offset of NUL-terminated filename relative to 0x00
        +0x02 u16  reserved     unused by 0x80027d64 (build metadata / padding)
        +0x04 u32  file_size    payload size in bytes
        +0x08 u32  file_offset  sector-aligned (2048-byte) offset from archive start
      char names[]              NUL-terminated filenames (mostly ASCII; 4 entries use CP932)
```

- Payloads start at `align_up(dir_size, 2048)` and every file is padded to a 2048-byte sector boundary.
- Runtime lookup (`0x80027ecc`): converts `file_offset >> 11` to a sector delta added to the archive's base disc LBA.
  Growing any file inside an archive only requires updating `file_size`, `file_offset`, the archive's own header, and
  the copy of that header inside `ROTENTRY.BIN`.
- **Non-ASCII (CP932) filenames** (preserve raw bytes when repacking):
  - `GRAPH.GRP[1310]`: `LL13改.DIV` (`4c 4c 31 33 89 fc 2e 44 49 56`)
  - `SOUND00.GRP[273]` and `SOUND00.GRP[305]`: `ごちゃ~1.TXT` (two entries share this name)
  - `SOUND00.GRP[318]`: `告BGM.TXT`

## 2. `ROTENTRY.BIN` (63,708 bytes)

Master index loaded once at startup into RAM pointer `*(u32*)0x80085960` (`0x80027b84`):

```
0x0000  u32  root_count (= 23)
0x0004  RootEntry[23] (16 bytes each):
          +0x00 u16  name_off     offset to NUL-terminated disc filename
          +0x02 u16  flags        0 = .GRP/.BIN archive; 2 = 2048B STR; 3 = 2336B STR
          +0x04 u32  runtime_lba  0 on disc; filled at boot with CD LBA
          +0x08 u32  dir_size     archive dir_size (flags==0) or sector count (flags!=0)
          +0x0C u32  runtime_ptr  0 on disc; filled at boot with pointer to cached dir header
0x0174  char root_names[]         NUL-terminated filenames (ends at 0x0264)
0x0264  Archive headers           exact copies of each archive's `data[:dir_size]`, each aligned to 4 bytes
```

- **verified**: every one of the 20 archive headers (`data[:dir_size]`) matches `ROTENTRY.BIN` byte-for-byte at its
  4-byte-aligned position from `0x0264` to `0xf8d9` (`len = 0xf8dc` with 3 trailing pad bytes).
- **Important for builds**: whenever any `.GRP` / `.BIN` archive's internal offsets or sizes change, BOTH the archive
  header at offset 0 of that file AND its embedded copy inside `ROTENTRY.BIN` must be updated together.

## 3. `DATALINKER_V1.00` (`.PCK` / `DEFANI.DAT`)

Used by all 86 `.PCK` files in `DATA.GRP` plus `DEFANI.DAT`:

```
0x00  char[16]  "DATALINKER_V1.00"
0x10  u32       count
0x14  Entry[count] (12 bytes each):
        +0x00 u32  name_off   offset to NUL-terminated filename
        +0x04 u32  size       payload byte length
        +0x08 u32  data_off   byte offset of payload
      char names[]            NUL-terminated filenames
      u8   payloads[]         concatenated raw files (no sector alignment)
```

- **Important duplication**: `DATA.GRP/*.PCK` bundles duplicate copies of some scripts and graphics:
  - 5 `.WDT` scripts (`HARUKI_2.WDT`, `HARUKI_3.WDT`, `D_HOLY.WDT`, `D_HOLY2.WDT`, `D_HOLY3.WDT`) exist in BOTH
    `SYSD.GRP` and `DATA.GRP/*.PCK` (identical live data; only uninitialized compiler padding past NUL in 25-byte
    label names differs). Both copies must be patched.
  - 223 `.DIV`/`.TIM`/`.ANI`/`.MSK` entries duplicate `GRAPH.GRP`/`SYSG.GRP` (including `N-827.DIV`, `N-828.DIV`,
    `Ymoji24.div`), while 234 entries exist ONLY inside `DATA.GRP/*.PCK` (notably `SISYA00..02.PCK/Ymoji00..24.div`,
    `Yyokoku0..3.div`, and `MF*.div`).

## 4. Other inner containers

- **`.FUS`** (`DKGT.BIN`, `DKGD.BIN`, `DKGM.BIN`, `DACT.BIN`): concatenated standard PS1 `.TIM` images (`0x00000010`
  magic, 4-byte aligned, no outer header). Verified on `FACE.FUS` (5 TIMs), `MENU.FUS` (5 TIMs), `OMAKEICO.FUS`
  (9 TIMs), `YOKOKUP.FUS` (10 TIMs), `LIFONT*.FUS`, `LAFONT.FUS`, `ACTSET.FUS`, `NEWPACK.FUS`.
- **`MMG.BIN/{BJ,SL,PK}.BIN`**: offset table of `u32[count]` where `count = offsets[0] / 4` (13, 20, 13 entries), each
  pointing to a Pandora Box LZSS-compressed `.TIM` image. Verified: all 46 TIMs decompress and render cleanly.
- **`MINI3D.GRP/*.MAG`** (`ETC.MAG`, `GRAPH2D.MAG`, `GRAPH3D.MAG`): `u32 count`, `u32 sizes[count]`, followed by
  a reserved header through 0x123 and concatenated blocks. The first 0x8D8 bytes at ETC.MAG+0x124
  are a font. Do not decode the whole archive as raw textures.
