"""The English disc files write only where they may, and every script pointer lands on its English (the romdiff)."""
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build  # noqa: E402
import insert  # noqa: E402
from dkg_text import script_records  # noqa: E402
from extract import NON_TEXT, sources  # noqa: E402
from pandora import decompress, members, u32  # noqa: E402

EXPECTED = {"SYSD.GRP", "DATA.GRP", "OVERLAY.GRP", "FONT.GRP", "SYSDATA.GRP", "SYSG.GRP", "GRAPH.GRP",
            "DKGT.BIN", "DKGD.BIN", "DKGM.BIN", "DACT.BIN", "MMG.BIN", "SLPS_023.91", "ROTENTRY.BIN"}
# Offsets in the decompressed EXE body that the build may change.
EXE_RANGES = [(0x0, 0x5a00),            # .rdata strings, camp/status templates, the ASCII hook at 0x9a0
              (0x759c, 0x7610),         # trailer player call
              (0x83f4, 0x83fc), (0x0a4bc, 0x0a4c4), (0x0a5b4, 0x0a63c), (0x0b3fc, 0x0b408), (0x0b788, 0x0b7a8), (0x0c37c, 0x0c380),
              (0x0fe0c, 0x0fe10), (0x13f38, 0x13f3c), (0x14340, 0x14348), (0x1437c, 0x14380),  # heap, UI/camp/name, ASCII hooks
              (0x15520, 0x15800),       # movie player calls
              (0x16be8, 0x16bfc),       # second heap init
              *[(at - 0x80010000, at - 0x8000fffc) for at in insert.EQUIP_X],
              (0x23000, 0x25000),       # addiu immediates that reach the memory card messages
              (0x280fc, 0x2810c), (0x5ab28, 0x5c09c), (0x5c99c, 0x5c9ca),  # time format, 9px font, card title
              (0x68f48, 0x6ab51),       # pointer banks, status/recovery/save strings
              (0x73700, 0x73a40)]       # short names and their $gp pool


def original(name):
    return (build.DISC / "tree" / name).read_bytes()


@pytest.fixture(scope="module")
def built():
    return insert.files()


def leaves(data, prefix=""):
    for name, body in members(data):
        if body.startswith(b"DATALINKER_V1.00"):
            yield from leaves(body, f"{prefix}{name}/")
        else:
            yield prefix + name, body


def test_only_expected_files_and_members_change(built):
    assert set(built) == EXPECTED
    text = {name for name, _ in sources()} | set(insert.FONTS) | {"DKGM_O.BIN"}
    for name, data in built.items():
        if name in ("SLPS_023.91", "ROTENTRY.BIN"):
            continue
        old, new = list(leaves(original(name))), list(leaves(data))
        assert [n for n, _ in old] == [n for n, _ in new], name
        for (member, a), (_, b) in zip(old, new):
            leaf = member.rsplit("/", 1)[-1].upper()
            if a != b and leaf not in text:
                assert leaf.endswith((".TIM", ".DIV", ".FUS")) or name == "MMG.BIN", f"{name}/{member}"


def test_scripts_point_at_their_english(built):
    done = insert.translations()
    new = {n.upper(): b for f in ("SYSD.GRP", "DATA.GRP") for n, b in members(built[f])}
    old = {n.upper(): b for f in ("SYSD.GRP", "DATA.GRP") for n, b in members(original(f))}
    checked = 0
    for name, rows in sources():
        if name not in new or name == "TITLE.TXT" or name.startswith("EVENT"):
            continue
        a, b = old[name], new[name]
        for row in rows:
            entry = done.get(f"{name}_{row.offset:06X}")
            if row.kind in NON_TEXT or not entry:
                continue
            for ref in row.refs:
                at = u32(b, ref)
                assert b[at:at + len(entry[0]) + 1] == entry[0] + b"\0", f"{name}_{row.offset:06X}"
                checked += 1
        end_a, end_b = u32(a, 0), u32(b, 0)
        assert a[end_a:] == b[end_b:], f"{name}: label table"
        pool = min(r.offset for r in script_records(a))
        refs = {i for r in script_records(a) for ref in r.refs for i in range(ref, ref + 4)}
        code = [i for i in range(4, pool) if a[i] != b[i] and i not in refs]
        assert len(code) <= 64, f"{name}: {len(code)} bytecode bytes changed"  # only choice frame widths
    assert checked > 10000


def test_exe_writes_stay_in_range(built):
    a = decompress(original("SLPS_023.91")[0x800:])[8:]
    b = decompress(built["SLPS_023.91"][0x800:0x37cd8])[8:]
    assert built["SLPS_023.91"][0x37cd8:] == original("SLPS_023.91")[0x37cd8:]
    def repointed(i):  # the low half of an addiu that now reaches a moved string (lui unchanged)
        return i % 4 < 2 and u32(a, i & ~3) >> 26 == 9 and u32(a, i & ~3) >> 16 == u32(b, i & ~3) >> 16

    stray = [i for i in range(len(a)) if a[i] != b[i] and not any(lo <= i < hi for lo, hi in EXE_RANGES)
             and not repointed(i)]
    assert not stray, [hex(i) for i in stray[:12]]
    assert not any(b[len(a):insert.ARENA - 0x80010000])  # nothing in .bss


def test_overlays_change_only_text_and_its_pointers(built):
    done = insert.translations()
    old = dict(members(original("OVERLAY.GRP")))
    new = dict(members(built["OVERLAY.GRP"]))
    for name, rows in sources():
        if name not in old or name == "DKGM_O.BIN":
            continue
        a, b = old[name], new[name]
        assert len(a) == len(b), name
        allowed = set()
        for row in rows:
            entry = done.get(f"{name}_{row.offset:06X}")
            if row.kind in NON_TEXT or not entry:
                continue
            allowed.update(range(row.offset, row.offset + max(len(row.raw), insert.slot_sizes(name).get(row.offset, 0))))
            address = insert.OVL_BASE + row.offset
            for i in range(0, len(a) - 3, 4):
                if u32(a, i) == address:
                    allowed.update(range(i, i + 4))
            for hi, lo in insert.lui_refs(a, address) if len(entry[0]) > len(row.raw) else []:
                allowed.update((hi, hi + 1, lo, lo + 1))
        if name == "MINI3D.BIN":
            allowed.update(range(0x5c24, 0x5c2c))  # tools/asm/maze.asm
        elif name == "BATTLE.BIN":
            allowed.update(range(0x51dc, 0x51e0))  # battle command bar Y (0x9c -> 0x9a)
            allowed.update(range(0x5290, 0x529c))  # battle command bar slide Y reorder
            allowed.update(range(0x9614, 0x9616))  # battle command highlight width (48 -> 58px)
        elif name == "DKGT_O.BIN":
            allowed.update(range(0x3050, 0x3052))  # info page 1 blinking book icon X (0x58 -> 0xb0)
        stray = [i for i in range(len(a)) if a[i] != b[i] and i not in allowed]
        assert not stray, f"{name}: {[hex(i) for i in stray[:8]]}"
