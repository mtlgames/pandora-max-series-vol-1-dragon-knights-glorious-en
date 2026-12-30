"""Reviewed text locations in SLPS_023.91 and OVERLAY.GRP, all offsets from unpacked starts."""
from collections import defaultdict
from dataclasses import replace
from dkg_text import GAME, KANA, PLAIN, record, require
from pandora import u32

# Packed banks: [start, stop), alignment after NUL. Never step through code between banks.
BANKS = {
    "SLPS_023.91": [
        (0x2fc, 0x318, 4, "party"),
        (0x57c, 0x5c8, 4, "camp"),
        (0xa24, 0xb08, 4, "status"),
        (0xc34, 0xd20, 4, "equipment"),
        (0xd94, 0x50b4, 4, "table"),
        (0x69c94, 0x69d85, 1, "recovery"),
        (0x6a71c, 0x6ab51, 1, "save"),
    ],
    "ADVMAIN.BIN": [(0xd6c, 0xd8c, 4, "partner")],
    "BATTLE.BIN": [(0x1107c, 0x11181, 1, "result"), (0x1134c, 0x11841, 1, "battle")],
    "DKGT_O.BIN": [(0x1d0, 0x42c, 4, "staff"), (0xe24, 0x135c, 4, "credits")],
    "MINI3D.BIN": [(0x210, 0x28c, 4, "labyrinth"), (0x2a0, 0x4ac, 4, "labyrinth")],
    "NAME.BIN": [(0xdc3, 0xede, 1, "name")],
    "BJ.BIN": [(0x150, 0x1ac, 4, "casino")],
    "POKER.BIN": [(0x184, 0x1bc, 4, "casino"), (0x1d0, 0x240, 4, "casino"),
                  (0x25c, 0x270, 4, "casino")],
    "SLOT.BIN": [(0x1c0, 0x204, 4, "casino")],
}

# Isolated strings or starts of fixed-size slots. Debug diagnostics mix ASCII and CP932.
SLOTS = {
    "SLPS_023.91": {
        "label": [0x28, 0xb4, 0xf4],
        "debug": [0x60, 0x13c, 0x160, 0x180, 0x50c0, 0x50dc, 0x50f8, 0x5130, 0x513c, 0x5158,
                  0x51d0, 0x51e4, 0x51f8, 0x523c, 0x5388, 0x53a0, 0x53bc, 0x53f4, 0x542c,
                  0x5454, 0x54e4, 0x54f0, 0x5500, 0x551c, 0x5530, 0x5548, 0x55ec, 0x5638,
                  0x59a0, 0x73794, 0x7379c],
        "party": [*range(0x214, 0x2d4, 32), *range(0x34c, 0x3c4, 20), *range(0x3d8, 0x4f8, 48)],
        "item_help": range(0x608, 0x988, 128),
        "stats": range(0x5660, 0x59a0, 64),
        "time": [0x280fc],
        "status": [0x69be0],
        "control": [0x69c3c, 0x69c41],
        "spacing": [0x73a38],
    },
    "ADVMAIN.BIN": {
        "debug": [4, 0x3f8],
        "shop": [0x2a4, 0x2c4, 0x2c8, 0x3cc, 0x3d8, 0x5e0],
        "partner": range(0x620, 0xd60, 64),
        "spacing": [0xd64],
        "control": [0x3c, 0x13c, 0x260, 0x2a0, 0x2cc, 0x4d8, *range(0x4e4, 0x540, 12), 0xd8c],
    },
    "BATTLE.BIN": {"commands": [0x11038], "control": [0x1129f]},
    "DKGD_O.BIN": {"trailer": [0x160, 0x1fc, 0x338, 0x4bc, 0x604, 0x6d8, 0x830, 0x8c0,
                               0xaf8, 0xbd0, 0xdac, 0xf74, 0x1010, 0x10e4, 0x1184, 0x1274]},
    "MINI3D.BIN": {"labyrinth": [0x204], "control": [0x1fc, 0x208]},
    "MOVE2D.BIN": {"debug": [0xb34]},
}

# Direct arrays only, excluding tables-of-tables. Two empty literals are shared by many fields.
POINTER_BANKS = [(0x68f48, 0x69068, "character"), (0x69068, 0x694c8, "item"),
                 (0x694f0, 0x69800, "skill"), (0x69838, 0x698e8, "enemy"),
                 (0x698e8, 0x69aa0, "chapter"), (0x69aa0, 0x69b4c, "battle"),
                 (0x69c60, 0x69c6c, "recovery"), (0x69c78, 0x69c94, "recovery")]


def literal(data, pos, kind):
    if kind in ("debug", "label"):
        return record(pos, data[pos:data.index(0, pos)], kind, codec=PLAIN)
    _, used = GAME.decode(data, pos)
    return record(pos, data[pos:pos+used-1], kind)


def exe_tables(data, rows):
    refs = defaultdict(list)
    groups = {}
    for start, stop, kind in POINTER_BANKS:
        for ptr in range(start, stop, 4):
            if not u32(data, ptr):
                continue
            pos = u32(data, ptr) - 0x80010000
            refs[pos].append(ptr)
            groups.setdefault(pos, kind)
    for pos, pointers in refs.items():
        if pos in (0x737cc, 0x739a0):
            require(data[pos] == 0, "shared empty string changed")
            rows[pos] = record(pos, b"", "empty")
        elif 0x737b4 <= pos < 0x739a0:
            rows[pos] = literal(data, pos, groups[pos])
        require(pos in rows, f"pointer {pointers[0]:#x} to unknown string {pos:#x}")
        rows[pos] = replace(rows[pos], kind=groups[pos] if rows[pos].raw else "empty", refs=tuple(pointers))
    require(all(r.kind != "table" for r in rows.values()), "unreferenced table literal")
    # The BIOS title has a 46-byte fixed prefix and an 18-byte time field rewritten on save.
    rows[0x5c99c] = record(0x5c99c, data[0x5c99c:0x5c9ca], "card_title")
    rows[0x5c9ca] = record(0x5c9ca, data[0x5c9ca:0x5c9dc], "clock")


def static_records(name, data):
    rows = {}
    for start, stop, align, kind in BANKS.get(name, []):
        pos = start
        while pos < stop:
            row = literal(data, pos, kind)
            require(row.raw, f"{name}: empty {kind} record at {pos:#x}")
            rows[pos] = row
            pos = (pos + len(row.raw) + align) & -align
        require(pos == stop, f"{name}: {kind} ended at {pos:#x}, expected {stop:#x}")
    for kind, starts in SLOTS.get(name, {}).items():
        for pos in starts:
            require(pos not in rows, f"duplicate {pos:#x}")
            rows[pos] = literal(data, pos, kind)
    if name == "SLPS_023.91":
        exe_tables(data, rows)
    if name == "NAME.BIN":
        for i in range(6):
            ptr = 0xc68 + 4*i
            pos = u32(data, ptr) - 0x801c9eb8
            require(pos == 0xc80 + i*50, "unexpected grid pointer")
            rows[pos] = record(pos, data[pos:pos+50], "grid", (ptr,))
    if name == "ADVMAIN.BIN":
        # Separate LUI/ADDIU references to the plus sign and blanks after these controls.
        for start, stop in [(0x2a8, 0x2c4), (0xd60, 0xd64)]:
            rows[start] = record(start, data[start:stop], "control")
    end = 0
    for pos, row in sorted(rows.items()):
        require(pos >= end, f"{name}: overlap at {pos:#x}")
        end = pos + len(row.raw)
        if not row.jp.strip() and row.kind != "empty":
            row = replace(row, kind="spacing")
        yield row
    # Scan the entire original image, including code and apparently text-free overlays.
    # Psy-Q lookup tables contain two identical, incidental kana sequences.
    for hit in KANA.finditer(data):
        if name == "SLPS_023.91" and hit.start() in (0x72241, 0x72257, 0x72611, 0x72627):
            continue
        require(any(r.offset <= hit.start() and hit.end() <= r.offset+len(r.raw) for r in rows.values()),
                f"{name}: uncovered kana at {hit.start():#x}")
