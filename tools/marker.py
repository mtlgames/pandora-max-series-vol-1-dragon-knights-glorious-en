"""In-place marker disc. Map compact screen codes back to source IDs in work/marker/index.tsv."""
from collections import Counter
from pathlib import Path
import re
import tempfile

import build
from dkg_text import GAME, LEGACY, ROOT, require
from english_font import english_font
from extract import NON_TEXT, original, sources
from pandora import compress, decompress, members, u32

OUT = ROOT / "work/marker"
EXE = "SLPS_023.91"
PROBE = " The quick brown fox jumps over the lazy dog. "
# Formatting only. The FE battle font has just H, P, T, slash, space and digits.
TEMPLATES = {"MINI3D.BIN_00047C", "MINI3D.BIN_000494", "SLPS_023.91_069BE0",
             "NAME.BIN_000DC3", "NAME.BIN_000DFA"}
GRID = ("ABCDEFGHIJKLMNOPQRSTUVWX", "YZabcdefghijklmnopqrstuv",
        "wxyz0123456789.,!?'-+&()", "abcdefghijklmnopqrstuvwxyz"[:24],
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:24], "YZyz 0123456789.:;!?/+-*")


def archive(data, change):
    out = bytearray(data)
    top = 20 if data.startswith(b"DATALINKER_V1.00") else 8
    for i, (name, body) in enumerate(members(data)):
        new = change(name.upper(), body)
        if new != body:
            require(len(new) == len(body), f"{name}: changed allocation")
            pos = u32(data, top+12*i+8)
            out[pos:pos+len(body)] = new
    return bytes(out)


def patch_exe(data, body):
    body = body[:0x5ab28] + english_font(body[0x5ab28:0x5c09c], 9) + body[0x5c09c:]
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        path = Path(tmp)/"body.bin"
        path.write_bytes(body)
        require(body[0x9a0:0x9b8] == bytes(24), "ASM padding occupied")
        build.run(ROOT/"tools/armips/armips.exe", ROOT/"tools/asm/english.asm", "-erroronwarning", cwd=tmp)
        patched = path.read_bytes()
    changes = {i & ~3 for i, (x, y) in enumerate(zip(body, patched)) if x != y}
    require(len(patched) == len(body) and changes == {*range(0x9a0, 0x9b8, 4), 0xb3fc, 0xb400, 0xb404,
                                                      0xb788, 0xb7a4, 0xc37c, 0x13f38, 0x14340, 0x14344, 0x1437c},
            "unexpected ASM footprint")
    raw = decompress(data[0x800:0x37cd8])[:8]+patched
    stream = compress(raw)
    require(len(stream) <= 0x374d8 and decompress(stream) == raw, f"EXE repack failed: {len(stream)} bytes")
    print(f"EXE fits with {0x374d8-len(stream)} bytes spare")
    return data[:0x800] + stream.ljust(0x374d8, b"\0") + data[0x37cd8:]


def patch_maze(data):
    require(data[0x5c24:0x5c34].hex() == "0000438c0780023ca842070cacc043ac", "unexpected maze font loader")
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        path = Path(tmp)/"maze.bin"
        path.write_bytes(data)
        build.run(ROOT/"tools/armips/armips.exe", ROOT/"tools/asm/maze.asm", "-erroronwarning", cwd=tmp)
        patched = path.read_bytes()
    require(patched == data[:0x5c24] + bytes.fromhex("0780023ca8c0438c") + data[0x5c2c:],
            "unexpected maze hook")
    return patched


def segments(row):
    """Keep commands and arguments intact except Japanese punctuation grouping."""
    if row.kind in ("debug", "card_title", "title", "title_key"):
        return [len(row.raw)]
    codec = LEGACY if row.kind == "legacy" else GAME
    parts = []
    for s in re.split(r"(\{\w+(?::\w+)?\})", row.jp):
        if not s or s.startswith(("{keep:", "{pair}")):
            continue
        raw = codec.encode(s)
        if s.startswith("{"):
            parts.append(raw)
        elif parts and isinstance(parts[-1], int):
            parts[-1] += len(raw)
        else:
            parts.append(len(raw))
    return parts


def compact(i):
    digits = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return (compact(i//36) if i >= 36 else "") + digits[i % 36]


def marker(row, parts, code):
    if row.kind == "character":
        # Name entry and the save store two bytes per selectable character.
        text = (code + "x")[:min(len(row.raw)//2, 8)]
        require(text.startswith(code), "character tag too long")
        return b"".join(bytes([128, ord(c)]) for c in text)
    if row.kind == "time":
        digits = iter(code.encode())
        return b"".join(a if isinstance(a, bytes) else bytes([next(digits)]) for a in parts)
    if row.kind == "grid":
        line = GRID[(row.offset-0xc80)//50]
        assert len(line) == 24
        return b"".join(bytes([128, ord(c)]) for c in line)+b"\x01\x07"
    if row.kind == "card_title":
        return ("ＤＫＧ" + "".join(chr(0xfee0+ord(c)) for c in code)).ljust(23, "　").encode("cp932")
    if row.kind == "debug":
        return (code + "".join(re.findall("%.", row.jp))).encode("ascii")
    if row.kind in ("title", "title_key"):
        # TITLE.TXT is a CRLF stream, not a bank of zero-terminated literals.
        return (f"[{code}]" + PROBE*3)[:len(row.raw)].encode("ascii")
    out = bytearray()
    tagged = False
    for size in parts:
        if isinstance(size, bytes):
            out.extend(size)
            continue
        if row.kind == "save" and row.offset == 0x6aad9:
            size = min(size, 4)
        if row.kind == "labyrinth":
            size = min(size, 5)
        if row.kind == "shop" and row.offset == 0x2a4:
            # ADVMAIN copies the two-byte separator verbatim into a formatted
            # list. Padding a one-byte x with NUL ends the list after price #1.
            return b"\x80" + code.encode("ascii")
        if size >= len(code):
            label = f"[{code}]" if size >= len(code)+2 else code
            tagged = True
        else:
            label = "."
        out.extend((label + PROBE*10)[:min(size, 36)].rstrip().encode("ascii"))
    require(tagged, f"{row.offset:x}: missing tag {code}")
    return bytes(out)


def make_index(catalog):
    entries, codes, keys = [], {}, {}
    for name, rows in catalog.items():
        for row in rows:
            if row.kind in NON_TEXT:
                continue
            sid = f"{name}_{row.offset:06X}"
            if sid in TEMPLATES:
                continue
            parts = segments(row)
            room = max((n for n in parts if isinstance(n, int)), default=0)
            if row.kind in ("title", "title_key"):
                keys.setdefault(row.raw, sid)
            entries.append((room, sid, name, row, parts))
    for room, sid, name, row, parts in sorted(entries):
        if room and row.kind != "grid":
            codes[sid] = compact(len(codes))
    changes = {}
    index = ["id\tcode\tkind\thex"]
    for room, sid, name, row, parts in entries:
        require(room, f"{sid}: unexpected control template")
        key = keys[row.raw] if row.kind in ("title", "title_key") else sid
        code = codes.get(key, f"grid{(row.offset-0xc80)//50}")
        if sid == "ADVMAIN.BIN_0002A4":
            code = "x"  # Single fixed-pitch cell. All generated IDs are uppercase.
        raw = marker(row, parts, code)
        require(len(raw) <= len(row.raw), sid)
        index.append(f"{sid}\t{code}\t{row.kind}\t{raw.hex()}")
        changes.setdefault(name, []).append((row.offset, row.raw, raw.ljust(len(row.raw), b"\0")))
    (OUT/"index.tsv").write_text("\n".join(index)+"\n", encoding="utf8")
    return changes


def marker_files():
    OUT.mkdir(parents=True, exist_ok=True)
    changes = make_index(dict(sources()))
    seen = Counter()

    def insert(name, data):
        if name.endswith(".PCK"):
            return archive(data, insert)
        if name in ("DKGFONT.BIN", "FONT.BIN", "FONT0.BIN", "CHILLFNT.BIN", "ROLLFONT.BIN"):
            return english_font(data, 15 if name == "FONT.BIN" else 0)
        if name not in changes:
            return data
        if name == "MINI3D.BIN":
            data = patch_maze(data)
        seen[name] += 1
        out = bytearray(data)
        for offset, old, new in changes[name]:
            require(data[offset:offset+len(old)] == old, f"{name} marker source mismatch")
            out[offset:offset+len(old)] = new
        return bytes(out)

    result = {}
    for name in ("SYSD.GRP", "DATA.GRP", "OVERLAY.GRP", "FONT.GRP", "SYSDATA.GRP",
                 "DKGT.BIN", "DKGD.BIN", "DKGM.BIN"):
        result[name] = archive((build.DISC/"tree"/name).read_bytes(), insert)
    data = original(EXE)
    result[EXE] = patch_exe(data, insert(EXE, decompress(data[0x800:])[8:]))
    require(seen.keys() == changes.keys() and sum(seen.values()) == len(changes)+5,
            f"missing files: {changes.keys()-seen.keys()}")
    print(f"{sum(map(len, changes.values()))} rows including keys and name grid, five mirrors")
    return result
