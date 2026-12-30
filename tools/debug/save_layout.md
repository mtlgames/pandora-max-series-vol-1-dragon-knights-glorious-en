# Memory card save layout (`BISLPS-02391-950DKG0`)

**Verified** by disassembling `SLPS_023.91` (`0x80028bd8`, `0x800291d4..0x80029c40`, `0x80030310`), parsing the embedded
variable descriptor table at `0x8006c238`, saving in-game to `work/saves/base.mcd`, and reloading edited `.mcd` saves
via `scene_states.py regen --sav-cases`.

## 1. PS1 Memory Card container (`.mcd`, 131,072 bytes)

- Directory frame for block `slot` (`1..15`) at offset `slot * 0x80`:
  - `+0x00`: `0x51` (in-use single block)
  - `+0x04`: `u32 size = 0x2000` (1 block = 8,192 bytes)
  - `+0x0A`: filename `BISLPS-02391-950DKG0` (NUL-terminated)
  - `+0x7F`: XOR checksum of bytes `0x00..0x7E`
- Block payload at offset `slot * 0x2000`:
  - `0x000..0x07F`: PS1 `SC` header (`SC\x13\x01`, 64-byte Shift-JIS title at `+0x04..+0x43` with fullwidth `HHH：MM：SS`
    playtime at `+0x32..+0x43`, 16-color icon CLUT at `+0x60..+0x7F`)
  - `0x080..0x1FF`: 3-frame animated icon (`3 * 0x80` bytes)
  - `0x200..0x20F`: 16-byte game magic `"PandoraBox950Sys"` (checked by `0x80029868` against `0x8006C200`)
  - `0x210..0x213`: `u32` tag `"DKG0"` (`0x30474B44`)
  - `0x214..0x217`: `u32 desc_size = 0x075C` (1,884 bytes)
  - `0x218..0x973`: verbatim copy of the variable descriptor table (`SLPS_023.91 @ 0x8006C23C`, first `u32` = `data_size = 0x0A21`)
  - `0x974..0x1394`: variable data block (`0x0A21` = 2,593 bytes; loaded into RAM `*(u32*)0x800859B0 = 0x80089EC8`)
- **Checksum**: no inner game-level checksum (`0x80029868` checks only the 16-byte magic); only the PS1 memory card
  directory frame XOR at `slot * 0x80 + 0x7F` is required.

## 2. Variable data block (`0x0A21` bytes, RAM base `0x80089EC8`)

| Offset | Type | Bank / Var | Meaning |
|---:|---|---|---|
| `0x0000` | `s32` | `-2 / 0x05` | Play time in frames (60 fps) |
| `0x0006` | `u16` | `-2 / 0x07` | Save-slot display title index (`SYSD.GRP/TITLE.TXT`, copied to `0x800859B8`) |
| `0x0008` | `u16` | `-2 / 0x08` | Resume script file index (`SYSD.GRP/FILELIST.TXT`, copied to `0x800859BA`) |
| `0x000A` | `s32` | `-2 / 0x09` | Resume script label index (`SYSD.GRP/LABEL.TXT`, copied to `0x800859BC`) |
| `0x000E` | `s32[6]` | `-2 / 0x0A` | System config / sound settings |
| `0x0026` | `s32` | `-1 / 0x01` | Gold (`0..9,999,999`; RAM `0x80089EEE`) |
| `0x002A` | `s8[4]` | `-1 / 0x02` | Active party IDs (`-1` empty; `0`=Dyke, `2`=Chico, `3`=Pat, `4`=Bobo, `5`=Lilith, `7`=Billy) |
| `0x002E` | `Item[256]` | `-1 / 0x03` | Inventory slots (`256 × 3B`: `u16 item_id`, `u8 qty`; `0x80028FB4`) |
| `0x032E` | `bit[1024]` | `-1 / 0x04` | Story, minigame (`0x29C..0x2A7`) & ending (`0x2BC..0x2D4`) flags (128 bytes) |
| `0x03AE` | `s8[12]` | `-1 / 0x1F` | Character affection (`-99..99`) |
| `0x03BA` | `u32[192]` | `-1 / 0xE0` | Script VM 32-bit globals |
| `0x06BA` | `s16[256]` | `-1 / 0xE4` | Script VM 16-bit globals |
| `0x08BA` | `u8[30]` | `-1 / 0xE5` | Script VM 8-bit globals |
| `0x08DE` | `u8` | `-1 / 0xE6` | Active mode / overlay ID (`0..14`) |
| `0x08E3` | `char[36]` | `0 / 0x10` | Custom name: Dyke (Shift-JIS, NUL-terminated) |
| `0x0907` | `Char[0x23]` | `0 / 0x11..0x20` | Dyke stats (`+0` Lv, `+1` EXP, `+5` HP, `+7` MaxHP, `+9` TP, `+B` MaxTP, `+D..10` stats, `+11..18` skills, `+19..1E` equip) |
| `0x092A` | `char[36]` | `1 / 0x10` | Custom name: Prill |
| `0x094E` | `Char[0x23]` | `2 / 0x11..0x20` | Chico stats |
| `0x0971` | `Char[0x23]` | `3 / 0x11..0x20` | Pat stats |
| `0x0994` | `Char[0x23]` | `4 / 0x11..0x20` | Bobo stats |
| `0x09B7` | `Char[0x23]` | `5 / 0x11..0x20` | Lilith stats |
| `0x09DA` | `char[36]` | `6 / 0x10` | Custom name: Bamuru |
| `0x09FE` | `Char[0x23]` | `7 / 0x11..0x20` | Billy stats (Side Story) |
