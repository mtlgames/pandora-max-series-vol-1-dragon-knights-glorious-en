"""PS1 Memory Card save editor for Dragon Knights Glorious (SLPS-02391).

Edits an existing game-written PS1 memory card image (.mcd, 131072 bytes) containing
BISLPS-02391-950DKG0 (slot 1..15) and updates the PS1 memory card directory XOR checksum
and SC header play-time display.

    python -X utf8 tools/debug/save.py work/saves/base.mcd --info
    python -X utf8 tools/debug/save.py work/saves/base.mcd -o work/saves/test_ch2.mcd \
        --chapter 2 --gold 999999 --level 50 --all-items 9 --unlock-omake --playtime 3661
"""
import argparse
import struct
import sys
from pathlib import Path

MCD_SIZE = 131072
BLOCK_SIZE = 8192
FRAME_SIZE = 128
MAGIC = b"PandoraBox950Sys"
SAVE_PREFIX = b"BISLPS-02391-950"

# Verified offsets inside the 0xA21-byte variable data block (SLPS_023.91 @ 0x8006C238):
OFF_PLAYTIME  = 0x0000  # s32 frames (60 fps)
OFF_TITLE_IDX = 0x0006  # u16 TITLE.TXT index
OFF_FILE_IDX  = 0x0008  # u16 FILELIST.TXT index
OFF_LABEL_IDX = 0x000A  # s32 LABEL.TXT index
OFF_GOLD      = 0x0026  # s32 gold (0..9999999)
OFF_PARTY     = 0x002A  # s8[4] party slots (-1=empty, 0=Dyke, 2=Chico, 3=Pat, 4=Bobo, 5=Lilith, 7=Billy)
OFF_ITEMS     = 0x002E  # u8[768] inventory item counts
OFF_FLAGS     = 0x032E  # u8[128] 1024 bit flags (minigames 0x29C..0x2A7, endings 0x2BC..0x2D4)
OFF_AFFECTION = 0x03AE  # s8[12] character affection (-99..99)
OFF_MODE      = 0x08DE  # u8 active overlay/mode

NAME_OFFSETS = {
    "dyke":   0x08E3,  # Bank 0 var 0x10 (36B)
    "prill":  0x092A,  # Bank 1 var 0x10 (36B)
    "bamuru": 0x09DA,  # Bank 6 var 0x10 (36B)
}

CHAR_BASES = {
    "dyke":   0x0907,  # Bank 0
    "chico":  0x094E,  # Bank 2
    "pat":    0x0971,  # Bank 3
    "bobo":   0x0994,  # Bank 4
    "lilith": 0x09B7,  # Bank 5
    "billy":  0x09FE,  # Bank 7
}

# Verified (title_idx, file_idx, label_idx) resume presets from TITLE.TXT / FILELIST.TXT / LABEL.TXT:
CHAPTER_PRESETS = {
    1: (0, 150, 21),   # １章・妖精の少女 -> 01_00.dat / Label0001
    2: (20, 154, 4),   # ２章・ハルキリアス全図 -> 02_00.dat / Label0131
    3: (32, 158, 8),   # ３章・日曜日の朝（１週目） -> 03_00.dat / Label0509
    4: (46, 167, 9),   # 最終章・いざ、聖地へ！ -> 04_00.dat / Label1098
}


def frame_xor(frame: bytes) -> int:
    x = 0
    for b in frame[:127]:
        x ^= b
    return x


def find_save_slot(mcd: bytearray, slot: int | None = None) -> int:
    slots = [slot] if slot is not None else range(1, 16)
    for s in slots:
        fr = mcd[s * FRAME_SIZE:(s + 1) * FRAME_SIZE]
        if fr[0] == 0x51 and fr[10:10 + len(SAVE_PREFIX)] == SAVE_PREFIX:
            return s
    raise ValueError("No Dragon Knights Glorious save found in memory card")


def locate_data(mcd: bytearray, slot: int) -> tuple[int, int, int]:
    blk_off = slot * BLOCK_SIZE
    if mcd[blk_off:blk_off + 2] != b"SC":
        raise ValueError(f"Slot {slot}: missing SC header")
    if mcd[blk_off + 0x200:blk_off + 0x210] != MAGIC:
        raise ValueError(f"Slot {slot}: missing {MAGIC!r} magic at +0x200")
    desc_sz = struct.unpack_from("<I", mcd, blk_off + 0x214)[0]
    data_sz = struct.unpack_from("<I", mcd, blk_off + 0x218)[0]
    data_off = blk_off + 0x218 + desc_sz
    if data_off + data_sz > blk_off + BLOCK_SIZE:
        raise ValueError(f"Slot {slot}: invalid desc_sz={desc_sz:#x} data_sz={data_sz:#x}")
    return blk_off, data_off, data_sz


def update_sc_playtime(mcd: bytearray, blk_off: int, frames: int) -> None:
    """Update the fullwidth HHH:MM:SS display at SC header +0x32..0x43 (matching 0x800294B8)."""
    total_sec = max(0, frames // 60)
    h = min(999, total_sec // 3600)
    m = (total_sec // 60) % 60
    s = total_sec % 60
    digits = f"{h:03d}：{m:02d}：{s:02d}".translate(str.maketrans("0123456789", "０１２３４５６７８９")).encode("cp932")
    # Title string starts at blk_off + 4; time sits at offset 0x32 inside the 64-byte title (0x8006C9CA - 0x8006C998)
    mcd[blk_off + 0x32:blk_off + 0x32 + len(digits)] = digits


def set_bit(mcd: bytearray, data_off: int, bit: int, val: int = 1) -> None:
    addr = data_off + OFF_FLAGS + (bit >> 3)
    mask = 1 << (bit & 7)
    if val:
        mcd[addr] |= mask
    else:
        mcd[addr] &= (~mask & 0xFF)


def fix_dir_checksum(mcd: bytearray, slot: int) -> None:
    base = slot * FRAME_SIZE
    mcd[base + 127] = frame_xor(mcd[base:base + FRAME_SIZE])


def dump_info(mcd: bytearray, slot: int) -> None:
    blk_off, data_off, data_sz = locate_data(mcd, slot)
    fr = mcd[slot * FRAME_SIZE:(slot + 1) * FRAME_SIZE]
    fname = fr[10:30].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    title = mcd[blk_off + 4:blk_off + 68].split(b"\x00", 1)[0].decode("cp932", errors="replace")
    playtime = struct.unpack_from("<i", mcd, data_off + OFF_PLAYTIME)[0]
    title_idx, file_idx = struct.unpack_from("<HH", mcd, data_off + OFF_TITLE_IDX)
    label_idx = struct.unpack_from("<i", mcd, data_off + OFF_LABEL_IDX)[0]
    gold = struct.unpack_from("<i", mcd, data_off + OFF_GOLD)[0]
    party = list(struct.unpack_from("<4b", mcd, data_off + OFF_PARTY))
    endings = sum(1 for b in range(0x2BC, 0x2D5) if (mcd[data_off + OFF_FLAGS + (b >> 3)] >> (b & 7)) & 1)
    print(f"Slot {slot}: {fname}  title={title!r}")
    print(f"  data_off={data_off:#x} data_sz={data_sz:#x} xor_ok={fr[127] == frame_xor(fr)}")
    print(f"  resume: title_idx={title_idx} file_idx={file_idx} label_idx={label_idx}")
    print(f"  playtime={playtime} frames ({playtime//3600}m {(playtime//60)%60}s)  gold={gold}  party={party}  endings={endings}/25")
    for cname, cb in CHAR_BASES.items():
        lv = mcd[data_off + cb]
        exp = struct.unpack_from("<i", mcd, data_off + cb + 1)[0]
        hp, mhp, tp, mtp = struct.unpack_from("<4H", mcd, data_off + cb + 5)
        print(f"  {cname:6s}: Lv={lv:2d} EXP={exp:7d} HP={hp:3d}/{mhp:3d} TP={tp:3d}/{mtp:3d}")
    for nkey, noff in NAME_OFFSETS.items():
        raw = bytes(mcd[data_off + noff:data_off + noff + 36]).split(b"\x00", 1)[0]
        print(f"  name[{nkey}]: {raw.decode('cp932', errors='replace')!r}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="game-written base .mcd file")
    ap.add_argument("-o", "--out", help="output .mcd path")
    ap.add_argument("--slot", type=int, help="memory card slot 1..15 (default: first DKG save)")
    ap.add_argument("--info", action="store_true", help="print save summary")
    ap.add_argument("--chapter", type=int, choices=sorted(CHAPTER_PRESETS), help="set resume point to chapter 1..4")
    ap.add_argument("--title-idx", type=int, help="override TITLE.TXT index")
    ap.add_argument("--file-idx", type=int, help="override FILELIST.TXT index")
    ap.add_argument("--label-idx", type=int, help="override LABEL.TXT index")
    ap.add_argument("--gold", type=int, help="set gold (0..9999999)")
    ap.add_argument("--playtime", type=int, help="set play time in seconds")
    ap.add_argument("--party", help="comma-separated 4 party IDs (e.g. 0,2,3,5; -1=empty)")
    ap.add_argument("--level", type=int, help="set all party characters' level (1..99) and scale HP/TP/stats")
    ap.add_argument("--all-items", type=int, metavar="QTY", help="set quantity QTY (0..99) for items 0..139")
    ap.add_argument("--unlock-omake", action="store_true", help="unlock all 12 minigames and all 25 endings")
    ap.add_argument("--set-flag", type=int, action="append", help="set bit flag index (0..1023)")
    ap.add_argument("--affection", type=int, help="set all 12 affection values (-99..99)")
    ap.add_argument("--dyke-name", help="set Dyke custom name (CP932, max 35 bytes)")
    ap.add_argument("--prill-name", help="set Prill custom name (CP932, max 35 bytes)")
    ap.add_argument("--en-names", action="store_true", help="encode --dyke-name/--prill-name as 2-byte 0x80+ASCII pairs")
    ap.add_argument("--equip", help="comma-separated weapon,armor,shield item IDs equipped on every party member")
    ap.add_argument("--items", help="comma-separated ID:QTY entries placed at the front of the inventory")
    a = ap.parse_args(argv)

    raw = Path(a.src).read_bytes()
    if len(raw) != MCD_SIZE:
        sys.exit(f"{a.src}: expected {MCD_SIZE}-byte PS1 .mcd, got {len(raw)}")
    mcd = bytearray(raw)
    slot = find_save_slot(mcd, a.slot)
    blk_off, data_off, _ = locate_data(mcd, slot)

    if a.chapter is not None:
        ti, fi, li = CHAPTER_PRESETS[a.chapter]
        struct.pack_into("<HH", mcd, data_off + OFF_TITLE_IDX, ti, fi)
        struct.pack_into("<i", mcd, data_off + OFF_LABEL_IDX, li)
    if a.title_idx is not None:
        struct.pack_into("<H", mcd, data_off + OFF_TITLE_IDX, a.title_idx)
    if a.file_idx is not None:
        struct.pack_into("<H", mcd, data_off + OFF_FILE_IDX, a.file_idx)
    if a.label_idx is not None:
        struct.pack_into("<i", mcd, data_off + OFF_LABEL_IDX, a.label_idx)
    if a.gold is not None:
        struct.pack_into("<i", mcd, data_off + OFF_GOLD, max(0, min(9999999, a.gold)))
    if a.playtime is not None:
        frames = max(0, a.playtime * 60)
        struct.pack_into("<i", mcd, data_off + OFF_PLAYTIME, frames)
        update_sc_playtime(mcd, blk_off, frames)
    if a.party is not None:
        ids = [int(x) for x in a.party.split(",")]
        if len(ids) != 4:
            sys.exit("--party requires 4 comma-separated IDs (use -1 for empty)")
        struct.pack_into("<4b", mcd, data_off + OFF_PARTY, *ids)
    if a.level is not None:
        lv = max(1, min(99, a.level))
        hp = min(999, 80 + lv * 10)
        tp = min(999, 40 + lv * 6)
        stat = min(99, 10 + lv)
        for cb in CHAR_BASES.values():
            mcd[data_off + cb] = lv
            struct.pack_into("<i", mcd, data_off + cb + 1, lv * lv * 50)
            struct.pack_into("<4H", mcd, data_off + cb + 5, hp, hp, tp, tp)
            for k in range(4):
                mcd[data_off + cb + 0x0D + k] = stat
            for s in range(8):
                mcd[data_off + cb + 0x11 + s] = min(9, max(1, lv // 10))
    if a.all_items is not None:
        qty = max(0, min(99, a.all_items))
        for slot_i in range(140):
            p = data_off + OFF_ITEMS + slot_i * 3
            if qty:
                struct.pack_into("<HB", mcd, p, slot_i + 1, qty)
            else:
                mcd[p:p + 3] = b"\x00\x00\x00"
    if a.items is not None:
        entries = [part.split(":") for part in a.items.split(",") if part.strip()]
        for slot_i, (iid, qty) in enumerate(entries):
            p = data_off + OFF_ITEMS + slot_i * 3
            struct.pack_into("<HB", mcd, p, int(iid), max(0, min(99, int(qty))))
    if a.equip is not None:
        eq = [int(x) for x in a.equip.split(",")]
        if len(eq) != 3:
            sys.exit("--equip requires 3 comma-separated item IDs (weapon,armor,shield)")
        for cb in CHAR_BASES.values():
            struct.pack_into("<3H", mcd, data_off + cb + 0x19, *eq)
    if a.unlock_omake:
        for b in range(0x29C, 0x2A8):
            set_bit(mcd, data_off, b, 1)
        for b in range(0x2BC, 0x2D5):
            set_bit(mcd, data_off, b, 1)
    for b in a.set_flag or []:
        set_bit(mcd, data_off, b, 1)
    if a.affection is not None:
        val = max(-99, min(99, a.affection))
        struct.pack_into("<12b", mcd, data_off + OFF_AFFECTION, *([val] * 12))
    for attr, key in (("dyke_name", "dyke"), ("prill_name", "prill")):
        val = getattr(a, attr)
        if val is not None:
            if a.en_names:
                enc = b"".join(bytes([0x80, ord(c)]) if c != " " else "　".encode("cp932") for c in val)
            else:
                enc = val.encode("cp932")
            if len(enc) > 35:
                sys.exit(f"--{key}-name too long ({len(enc)} > 35 bytes)")
            noff = data_off + NAME_OFFSETS[key]
            mcd[noff:noff + 36] = enc + b"\x00" * (36 - len(enc))

    fix_dir_checksum(mcd, slot)

    if a.out:
        out_p = Path(a.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_bytes(mcd)
        print(f"wrote {out_p}")
    if a.info or not a.out:
        dump_info(mcd, slot)
    return 0


if __name__ == "__main__":
    sys.exit(main())
