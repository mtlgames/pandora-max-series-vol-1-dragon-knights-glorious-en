"""The English disc files: text from script/, pictures from gfx/out/, fonts and the ASCII hook. See docs/re/insert.md."""
from bisect import bisect_right
from pathlib import Path
from struct import pack, unpack_from
import re
import tempfile

from PIL import Image

import batches
import build
import gfx
import marker
import marker_layout
import static_text
import subs
import tlform
from dkg_text import EVENTS, GAME, LEGACY, require
from english_font import english_font
from extract import NON_TEXT, original, sources
from pandora import compress, decompress, members, u32

ROOT = Path(__file__).resolve().parents[1]
EXE, OVL_BASE, EXE_BASE = "SLPS_023.91", 0x801c9eb8, 0x80010000
OVL_IDS = {"ADVMAIN.BIN": 5, "MOVE2D.BIN": 6, "WLDMAIN.BIN": 7, "BJ.BIN": 8, "POKER.BIN": 9, "SLOT.BIN": 10,
           "BATTLE.BIN": 11, "MINI3D.BIN": 12, "DACT_O.BIN": 13, "DKGD_O.BIN": 14, "NAME.BIN": 15, "DKGT_O.BIN": 16,
           "SNDTEST.BIN": 17}
ARENA = 0x80089eb8  # end of BSS, where the heap started; the heap is moved up past the relocated strings
FONTS = ("DKGFONT.BIN", "FONT.BIN", "FONT0.BIN", "CHILLFNT.BIN", "ROLLFONT.BIN")
EQUIP_X = (0x8001e394, 0x8001e490, 0x8001edb0, 0x8001eeac, 0x8001f60c, 0x8001f70c, 0x8001f944, 0x8001fafc)
ARCHIVES = ("SYSD.GRP","DATA.GRP", "OVERLAY.GRP", "FONT.GRP", "SYSDATA.GRP", "SYSG.GRP", "GRAPH.GRP",
            "DKGT.BIN", "DKGD.BIN", "DKGM.BIN", "DACT.BIN", "MMG.BIN")
# Name entry cells, five-letter groups split by blank cells, 24 cells a row like the Japanese grid.
GRID = ("ABCDE abcde 01234 .,!?'-", "FGHIJ fghij 56789 &+/():", "KLMNO klmno              ",
        "PQRST pqrst              ", "UVWXY uvwxy              ", "Z     z                  ")


def encode(markup, codec=GAME):
    """One byte per printable ASCII letter (tools/asm/english.asm), the game's codes for everything else."""
    out = b""
    for part in re.split(r"(\{[^}]*\})", markup):
        if part.startswith("{"):
            out += codec.encode(part)
        else:
            out += b"".join(bytes([ord(c)]) if 32 <= ord(c) < 127 else codec.encode(c) for c in part)
    return out


def pairs(text):
    """Two bytes a letter: the name entry screen edits names in two-byte cells."""
    return b"".join(bytes([128, ord(c)]) if c != " " else "　".encode("cp932") for c in text)


def exam_question(en, limit):
    """The question shares its first line with "Question N", drawn just before it; three lines fit above the choices."""
    text = re.sub(r"\[[^\]]*\]", lambda m: tlform.restore(m[0]), en.replace("[n]", " ")).replace("{nl}", " ")
    lines = tlform.wrap(text, limit, "Question 10 ")
    require(len(lines) <= 3, f"exam question too long: {en!r}")
    return " " + "{nl}".join(lines) + "{nl}"


def translations():
    """{id: (english bytes or None to keep, entry)} for every extracted row."""
    out = {}
    for _, _, entries in batches.docs():
        for e in entries:
            row, sid = e["_row"], e["id"]
            kind, en = row["kind"], row["en"]
            if sid in marker.TEMPLATES:
                continue
            if kind == "grid":
                line = GRID[(int(sid.rsplit("_", 1)[1], 16) - 0xc80) // 50]
                new = pairs(line[:24].ljust(24)) + b"\x01\x07"
            elif kind == "card_title":
                new = "".join("　" if c == " " else chr(0xfee0 + ord(c)) for c in "Dragon Knights Glorious")
                new = new.encode("cp932")
            elif kind == "render":
                # A speaker label alone ("Porche:" and the opening quote) has no en but still needs composing.
                if not en and not re.sub(r"\{[^}]*\}|[　 ]", "", row["jp"]):
                    continue
                try:
                    if sid.startswith("SHIKEN") and e["box"] == "narration" and row["jp"].startswith("　"):
                        new = encode(exam_question(en, e["max"] or 289))
                    else:
                        markup = tlform.compose(row, en, e["box"], e["max"] or 289)[0]
                        if e["box"] == "bag" and tlform.measure(markup) > e["max"]:
                            markup = "{spacing:00}" + markup + "{spacing:7F}"  # fixed canvas: close up the letters
                        new = encode(markup)
                except ValueError as err:
                    raise ValueError(f"{sid}: {err}") from None
            elif not en:
                continue
            elif kind == "character":
                new = pairs(en.replace("[Daik]", "Daik"))
            else:
                en = re.sub(r"\[[^\]]*\]", lambda m: tlform.restore(m[0]), en)  # [n] and other translator tokens
                if kind == "legacy":
                    en = en.replace("{nl}", "{caret_m}")  # these two unused demos break lines with a literal ^m
                # English layout coordinates / tight spacing for fixed UI panels (preserves JP token parity in script/)
                if sid == "SLPS_023.91_000598":
                    en = ("{xy:1000}" + en.replace("{xy:141C}", "{xy:121C}").replace("{xy:1438}", "{xy:0638}")
                          .replace("{xy:0854}", "{xy:1454}").replace("{xy:1470}", "{xy:1470}"))
                elif sid == "SLPS_023.91_000304":
                    en = en.replace("{xy:4000}", "{xy:3200}").replace("{xy:7000}", "{xy:7B00}")
                elif sid == "SLPS_023.91_000C38":
                    en = en.replace("{xy:0E20}", "{xy:0020}")
                elif sid == "SLPS_023.91_000CF0":
                    en = ("{xy:0C00}" + en.replace("{xy:0018}", "{xy:1318}").replace("{xy:0030}", "{xy:1630}")
                          .replace("{xy:0848}", "{xy:0948}").replace("{xy:0060}", "{xy:0A60}"))
                elif sid == "SLPS_023.91_06AB24":
                    en = en.replace("  Continue", "      Continue").replace("  Return", "      Return")
                elif sid == "DKGT_O.BIN_001124":
                    en = en.replace("{xy:0014}", "{xy:0014}{spacing:00}", 1)
                elif sid.startswith("MINI3D.BIN_"):
                    en = en.replace("{xy:4700}", "{xy:4A00}").replace("{xy:1843}", "{xy:0A43}")
                    if sid == "MINI3D.BIN_000418":
                        en = "{spacing:FF}{xy:3500}" + en
                    elif int(sid.rsplit("_", 1)[1], 16) in range(0x214, 0x410):
                        en = ("{clear}{spacing:FE}" + en[7:]) if en.startswith("{clear}") else ("{spacing:FE}" + en)
                new = encode(en, LEGACY if kind == "legacy" else GAME)
                if kind == "shop" and len(new) < len(row["jp"].encode("cp932")):
                    new = pairs(en)  # ADVMAIN copies two bytes of x, + and -: a NUL would end the list
                    require(len(new) == len(row["jp"].encode("cp932")), f"{sid}: not one cell")
            out[sid] = new, e
    return out


def widen(data, name, rows, done):
    """Choice frames are sized by an immediate in the script: grow it to the longest English choice."""
    calls = marker_layout.window_calls(data)
    offsets = list(calls)
    need = {}
    for row in rows:
        entry = done.get(f"{name}_{row.offset:06X}")
        if row.kind != "render" or not entry or entry[1]["box"] != "framed_choice":
            continue
        e = entry[1]
        markup = tlform.compose(e["_row"], e["_row"]["en"], e["box"], 9999)[0]
        width = max(tlform.measure(x) for x in batches.lines(markup))
        if width <= e["max"]:
            continue
        i = bisect_right(offsets, row.refs[0]) - 1
        call = offsets[i]
        var = 2 if calls[call] == "DSP_TSW6" else 1
        prefix = bytes.fromhex("0108080807ffe1") + bytes([var]) + bytes.fromhex("00090908")
        pos = data.rfind(prefix, max(0, call - 128), call)
        if pos < 0 and width <= 176:
            continue  # no width passed: the default 208px frame (the JP choices there already exceed 66px)
        require(pos >= 0 and width <= batches.WIDENED["framed_choice"], f"{name}: cannot widen {e['id']} ({width}px)")
        need[pos + len(prefix)] = max(need.get(pos + len(prefix), 0), width + 32)
    out = bytearray(data)
    # World map location banners (HARUKI_2/3.WDT, D_HOLY*.WDT): widen 1-line `12 00` windows (`N * 20` px)
    # and shift their `x = center - half` offset so English names fit on one line inside the 320px screen.
    loc_hdr = bytes.fromhex("1200080807ffe12100090908000009")
    for row in rows:
        entry = done.get(f"{name}_{row.offset:06X}")
        if row.kind != "render" or not entry or entry[1]["box"] != "location":
            continue
        px = tlform.measure(entry[1]["_row"]["en"])
        want_n = (px + 12 + 19) // 20
        for ref in row.refs:
            p = data.rfind(loc_hdr, max(0, ref - 90), ref)
            if p < 0:
                continue
            seg = data[p:ref]
            mw = re.search(rb"\x08\x00(.)\x0c\x00\x14\x09", seg, re.S)
            if not mw or mw.group(1)[0] >= want_n:
                continue
            out[p + mw.start(1)] = want_n
            # If X is `base - half` (`08 (00 xx | 01 xx xx) 0b 00 hh 09`), re-center and clamp right edge <= 316.
            mx = re.match(rb"\x08(\x00.|\x01..)\x0b\x00(.)\x09", seg[len(loc_hdr):], re.S)
            if mx:
                cx = int.from_bytes(mx.group(1)[1:], "little")
                new_w = want_n * 20
                new_x = max(4, min(316 - new_w, cx - new_w // 2))
                new_half = max(0, min(255, cx - new_x))
                out[p + len(loc_hdr) + mx.start(2)] = new_half
    for pos, width in need.items():
        m = re.compile(rb"(\x01..|\x00.)(?:([\x0a\x0b])(\x01..|\x00.))?\x09", re.S).match(data, pos)
        require(m, f"{name}: width expression at {pos:#x}")
        if m[2]:  # 208 +/- delta
            base = int.from_bytes(m[1][1:], "little")
            delta = width - base
            require(abs(delta) < 256 ** len(m[3][1:]), f"{name}: width delta {delta}")
            out[m.start(2)] = 0x0a if delta >= 0 else 0x0b
            out[m.start(3) + 1:m.end(3)] = abs(delta).to_bytes(len(m[3]) - 1, "little")
        else:
            require(width < 256 ** (len(m[1]) - 1), f"{name}: width {width}")
            out[pos + 1:m.end(1)] = width.to_bytes(len(m[1]) - 1, "little")
    return bytes(out)


def script(data, name, rows, done, locs=None):
    """A compiled script: strings that fit stay in their slot, longer ones go after the pool, before the labels."""
    end = u32(data, 0)
    out, extra = bytearray(widen(data, name, rows, done)), bytearray()
    for row in rows:
        sid = f"{name}_{row.offset:06X}"
        entry = done.get(sid)
        if row.kind in NON_TEXT or not entry:
            continue
        new, old = entry[0], row.raw
        require(data[row.offset:row.offset + len(old)] == old, f"{name}: source mismatch at {row.offset:#x}")
        if len(new) <= len(old):
            out[row.offset:row.offset + len(old)] = new.ljust(len(old), b"\0")
            if locs is not None:
                locs[sid] = (name, row.offset, new, row.kind)
            continue
        target = end + len(extra)
        for ref in row.refs:
            require(u32(data, ref) == row.offset, f"{name}: bad pointer at {ref:#x}")
            out[ref:ref + 4] = pack("<I", target)
        if locs is not None:
            locs[sid] = (name, target, new, row.kind)
        extra += new + bytes(4)
        extra += bytes(-len(extra) % 4)
    out[0:4] = pack("<I", end + len(extra))
    return bytes(out[:end] + extra + out[end:])


def event(data, name, rows, done, locs=None):
    """Headerless demo events: one string at the end of the file."""
    (row,) = rows
    sid = f"{name}_{row.offset:06X}"
    entry = done.get(sid)
    if not entry:
        return data
    if locs is not None:
        locs[sid] = (name, row.offset, entry[0], row.kind)
    out = data[:row.offset] + entry[0]
    return out + bytes((len(out) + (4 if row.kind == "legacy" else 7)) // 4 * 4 - len(out))


def lui_refs(data, address):
    """(lui offset, addiu offset) pairs that build `address`; the lui must feed nothing else."""
    found = []
    for i in range(0, len(data) - 3, 4):
        word = u32(data, i)
        if word >> 26 != 15:
            continue
        reg, high = word >> 16 & 31, (word & 0xffff) << 16
        uses = []
        for j in range(i + 4, min(i + 64, len(data) - 3), 4):
            v = u32(data, j)
            op, rs, rt = v >> 26, v >> 21 & 31, v >> 16 & 31
            if op in (9, 13, 32, 33, 35, 36, 37, 40, 41, 43) and rs == reg:
                low = v & 0xffff
                uses.append((op, high + (low - 0x10000 if low >= 0x8000 and op != 13 else low), j))
            if op in (9, 13, 15, 32, 33, 35, 36, 37) and rt == reg:
                break
        if any(a == address for _, a, _ in uses):
            require(len(uses) == 1 and uses[0][0] == 9, f"shared or odd lui for {address:#x} at {i:#x}: {uses}")
            found.append((i, uses[0][2]))
    return found


def slot_sizes(name):
    """Offsets of fixed-size slots, where English may use the whole slot."""
    sizes = {}
    for kind, starts in static_text.SLOTS.get(name, {}).items():
        if isinstance(starts, range):
            sizes.update(dict.fromkeys(starts, starts.step))
        elif kind == "party":
            for start in starts:
                sizes[start] = 32 if start < 0x34c else 20 if start < 0x3d8 else 48
    return sizes


class Arena:
    def __init__(self):
        self.data, self.seen = bytearray(), {}

    def add(self, text):
        if text not in self.seen:
            self.data += bytes(-len(self.data) % 4)  # menus read names as halfwords and words: keep the JP alignment
            self.seen[text] = ARENA + len(self.data)
            self.data += text + b"\0"
        return self.seen[text]


def image(data, name, base, rows, done, arena, out=None, free=None, locs=None):
    """EXE or overlay: in place, in the fixed slot, else moved. Pointer words go to the arena. A lui/addiu pair also
    goes there, except in the EXE (`free`), where a lui can feed several strings: keep the high half and use room
    freed by moved strings."""
    out, sizes = bytearray(data if out is None else out), slot_sizes(name)
    later = []
    for row in rows:
        sid = f"{name}_{row.offset:06X}"
        entry = done.get(sid)
        if row.kind in NON_TEXT or not entry:
            continue
        new, pos, old = entry[0], row.offset, row.raw
        require(data[pos:pos + len(old)] == old, f"{name}: source mismatch at {pos:#x}")
        if free is not None and row.kind == "save" and addius(data, base + pos):
            # English is shorter overall but not string by string: repack the card messages in their own bank
            free.append([pos, pos + len(old) + 1])
            out[pos:pos + len(old)] = bytes(len(old))
            later.append((sid, new, pos, base + pos))
        elif len(new) <= len(old):
            out[pos:pos + len(old)] = new.ljust(len(old), b"\0")
            if locs is not None:
                locs[sid] = (name, base + pos, new, row.kind)
        elif len(new) < sizes.get(pos, 0):
            out[pos:pos + sizes[pos]] = new.ljust(sizes[pos], b"\0")
            if locs is not None:
                locs[sid] = (name, base + pos, new, row.kind)
        else:
            address = base + pos
            words = [i for i in range(0, len(data) - 3, 4) if u32(data, i) == address]
            if words:
                target = arena.add(new)
                for i in words:
                    out[i:i + 4] = pack("<I", target)
                if locs is not None:
                    locs[sid] = (name, target, new, row.kind)
                # blank the moved Japanese: it pays for the arena in the compressed EXE. Not the $gp-relative names.
                if free is not None and pos < 0x70000 and not addius(data, address):
                    out[pos:pos + len(old)] = bytes(len(old))
                    free.append([pos, pos + len(old) + 1])
            else:
                later.append((sid, new, pos, address))
    if free is not None:
        out_free = merge(free)
    for sid, new, pos, address in sorted(later, key=lambda x: -len(x[1])):  # longest first packs best
        if free is None:
            refs = lui_refs(data, address)
            require(refs, f"{name}: {pos:#x} has no pointer to move it ({new!r})")
            target = arena.add(new)
            for hi, lo in refs:
                out[hi:hi + 2] = pack("<H", (target + 0x8000) >> 16)
                out[lo:lo + 2] = pack("<H", target & 0xffff)
            if locs is not None:
                locs[sid] = (name, target, new, "ovl")
            continue
        refs = addius(data, address)
        require(refs, f"{name}: {pos:#x} has no pointer to move it ({new!r})")
        half = (address + 0x8000) >> 16
        span = next((s for s in out_free if s[1] - (s[0] + 3 & ~3) > len(new) and (base + s[0] + 0x8000) >> 16 == half
                     and (base + s[0] + len(new) + 0x8004) >> 16 == half), None)
        require(span, f"{name}: no room near {pos:#x} for {new!r}")
        span[0] = span[0] + 3 & ~3
        target = base + span[0]
        out[span[0]:span[0] + len(new) + 1] = new + b"\0"
        span[0] += len(new) + 1
        for lo in refs:
            out[lo:lo + 2] = pack("<H", target & 0xffff)
        if locs is not None:
            locs[sid] = (name, target, new, "exe")
    return bytes(out)


def merge(spans):
    out = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1] + 3:  # alignment padding between two freed strings
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def addius(data, address):
    """Offsets of the addiu instructions whose lui + immediate gives `address`."""
    high, low = (address + 0x8000) >> 16, address & 0xffff
    found = set()
    for i in range(0, len(data) - 3, 4):
        word = u32(data, i)
        if word >> 26 != 15 or word & 0xffff != high:
            continue
        reg = word >> 16 & 31
        for j in range(i + 4, min(i + 256, len(data) - 3), 4):
            v = u32(data, j)
            if v >> 26 == 9 and v >> 21 & 31 == reg and v & 0xffff == low:
                found.add(j)
    return sorted(found)


def patch_exe(disc, body, arena):
    """ASCII hook, the arena after BSS and the heap base above it; recompress."""
    body = bytearray(body)
    marker.OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=marker.OUT) as tmp:
        path = Path(tmp) / "body.bin"
        path.write_bytes(body)
        build.run(ROOT / "tools/armips/armips.exe", ROOT / "tools/asm/english.asm", "-erroronwarning", cwd=tmp)
        body = bytearray(path.read_bytes())
    heap = (ARENA + len(arena) + 15) & ~15
    require(body[0x83f4:0x83fc] == bytes.fromhex("0980043cb89e8424"), "unexpected heap base code")
    body[0x83f4:0x83f6] = pack("<H", (heap + 0x8000) >> 16)
    body[0x83f8:0x83fa] = pack("<H", heap & 0xffff)
    # 80026BE8 initialises the heap again: a0 = base, a1 = 0x140000, nop in the delay slot
    require(body[0x16be8:0x16bfc] == bytes.fromhex("0980043cb89e84241400053cf595000c00000000"),
            "unexpected second heap init")
    size = 0x140000 - (heap - ARENA)
    body[0x16be8:0x16bea] = pack("<H", (heap + 0x8000) >> 16)
    body[0x16bec:0x16bee] = pack("<H", heap & 0xffff)
    body[0x16bf0:0x16bf2] = pack("<H", size >> 16)
    body[0x16bf8:0x16bfc] = pack("<I", 0x34a50000 | size & 0xffff)  # ori a1,a1,low
    body += bytes(ARENA - EXE_BASE - len(body)) + arena
    raw = decompress(disc[0x800:0x37cd8])[:8] + bytes(body)
    raw += bytes(-len(raw) % 4)
    stream = compress(raw)
    room = 0x374d8
    require(len(stream) <= room and decompress(stream) == raw, f"EXE repack failed: {len(stream)} > {room} bytes")
    print(f"EXE: {len(arena)} bytes of moved strings, {room - len(stream)} compressed bytes spare")
    return disc[:0x800] + stream.ljust(room, b"\0") + disc[0x37cd8:]


def pictures():
    """{original picture bytes: English bytes}; keyed by content, so every copy on disc changes."""
    out = {}
    for path in sorted((ROOT / "gfx").glob("*.tsv")):
        for row in gfx.rows(path.stem):
            if row["note"].startswith("keep"):
                continue
            old = bytes(gfx.source(row["image"]))
            new = gfx.Picture(old).encode(Image.open(gfx.OUT / path.stem / gfx.png(row["image"])))
            require(out.setdefault(old, new) == new, f"{row['image']}: two English versions of one picture")
    return out


def rebuild(data, change):
    """A .GRP/.BIN archive or DATALINKER pack with change(name, body) applied to each member."""
    pck = data.startswith(b"DATALINKER_V1.00")
    start = 20 if pck else 8
    entries = []
    for i, (name, body) in enumerate(members(data)):
        offset = u32(data, start + 12 * i + 8)
        entries.append((offset, i, name, body, change(name, body)))
    if all(body == new for _, _, _, body, new in entries):
        return data
    entries.sort(key=lambda e: (e[0], not e[3], e[1]))
    out = bytearray(data[:entries[0][0]])
    moved, old_end = {}, entries[0][0]
    grown = [e for e in entries if not e[3] and e[4]]  # empty members that gained data go last
    for offset, i, name, body, new in [e for e in entries if e not in grown] + grown:
        if e_grown := not body and new:
            offset = -1 - i
        if offset in moved:
            require(moved[offset][1] == new, f"{name}: shared member changed one way only")
            at = moved[offset][0]
        else:
            out += bytes(-len(out) % (1 if pck else 2048))  # packs are byte-packed, .GRP members start on a sector
            at = len(out)
            out += new
            moved[offset] = at, new
            old_end = offset + len(body)
        out[start + 12 * i + 4:start + 12 * i + 12] = pack("<II", len(new), at)
    tail = data[old_end:]
    if pck:
        out += tail
    else:
        out += bytes(-len(out) % 2048)
    return bytes(out)


def pictures_in(name, body, art):
    """A member that is a picture or a row of TIMs (.FUS)."""
    if body in art:
        return art[body]
    if name.endswith(".FUS"):  # concatenated TIMs, same sizes
        out = bytearray(body)
        for tim in gfx.tims(body):
            if tim in art:
                at = body.find(tim)
                require(len(art[tim]) == len(tim), "TIM changed size inside a .FUS")
                out[at:at + len(tim)] = art[tim]
        return bytes(out)
    return body


def mmg(body, art):
    """MMG table: u32 offsets, then one compressed TIM each."""
    count = u32(body, 0) // 4
    offsets = list(unpack_from(f"<{count}I", body))
    require(offsets == sorted(offsets), "MMG offsets out of order")
    parts = [body[a:b] for a, b in zip(offsets, [*offsets[1:], len(body)])]
    for i, part in enumerate(parts):
        tim = decompress(part)
        if tim in art:
            stream = compress(art[tim])
            parts[i] = stream + bytes(-len(stream) % 4)
    at, table = 4 * count, []
    for part in parts:
        table.append(at)
        at += len(part)
    return pack(f"<{count}I", *table) + b"".join(parts)


def patch_battle(data):
    """Raise the battle command bar text window by 2px (0x9c -> 0x9a) and widen the selection highlight (48 -> 58px)."""
    out = bytearray(data)
    require(u32(out, 0x51dc) == 0x3408009c, "BATTLE.BIN command bar init Y")
    require((u32(out, 0x5290), u32(out, 0x5294), u32(out, 0x5298)) == (0x3c01801e, 0xa428e8f2, 0x2508fffe),
            "BATTLE.BIN command bar slide Y")
    require(unpack_from("<H", out, 0x9614)[0] == 0x30, "BATTLE.BIN command highlight width")
    out[0x51dc:0x51e0] = pack("<I", 0x3408009a)
    out[0x5290:0x529c] = pack("<III", 0x2508fffe, 0x3c01801e, 0xa428e8f2)
    out[0x9614:0x9616] = pack("<H", 0x3a)
    return bytes(out)


def patch_dkgt(data):
    """Shift Extras > Information page 1 blinking book icon X (0x58 -> 0xb0) past the English last line."""
    out = bytearray(data)
    require(u32(out, 0x3050) == 0x24020058, "DKGT_O.BIN info book icon X")
    out[0x3050:0x3054] = pack("<I", 0x240200b0)
    return bytes(out)


def files(locs=None):
    """{disc file: new bytes} for the English disc."""
    done = translations()
    catalog = {name: rows for name, rows in sources()}
    art = pictures()
    arena = Arena()
    used, painted = set(), set()

    def change(name, data):
        key = name.upper()
        if key == "DKGM_O.BIN":
            require(not data, "DKGM_O.BIN is no longer empty")
            return subs.cue_file()
        if data.startswith(b"DATALINKER_V1.00"):
            return rebuild(data, change)
        if key in FONTS:
            return english_font(data, 15 if key == "FONT.BIN" else 0)
        if key in ("BJ.BIN", "PK.BIN", "SL.BIN") and len(data) > 4 and u32(data, 0) in (13 * 4, 20 * 4):
            return mmg(data, art)
        if key in catalog:
            used.add(key)
            rows = catalog[key]
            if key == "TITLE.TXT":
                lines = []
                for i, row in enumerate(rows):
                    sid = f"{key}_{row.offset:06X}"
                    entry = done.get(sid)
                    raw_line = entry[0] if entry else row.raw
                    if locs is not None and entry:
                        locs[sid] = (key, i, raw_line, "title")
                    lines.append(raw_line)
                return b"".join(line + b"\r\n" for line in [*lines, b"EOF"])
            if key in EVENTS:
                return event(data, key, rows, done, locs=locs)
            if key.endswith(".BIN"):
                if key == "MINI3D.BIN":
                    data = marker.patch_maze(data)
                elif key == "BATTLE.BIN":
                    data = patch_battle(data)
                elif key == "DKGT_O.BIN":
                    data = patch_dkgt(data)
                return image(data, key, OVL_BASE, rows, done, arena, locs=locs)
            return script(data, key, rows, done, locs=locs)
        new = pictures_in(key, data, art)
        if new != data:
            painted.add(name)
        return new

    result = {}
    for name in ARCHIVES:
        data = (build.DISC / "tree" / name).read_bytes()
        new = rebuild(data, change)
        if new != data:
            result[name] = new
    require(used >= catalog.keys() - {EXE, "DKGM_O.BIN"},f"text files not found: {sorted(catalog.keys() - used)[:8]}")
    disc = original(EXE)
    body = decompress(disc[0x800:])[8:]
    font = english_font(body[0x5ab28:0x5c09c], 9)
    used_font = len(font.rstrip(b"\0")) + 64  # the last glyph may end in blank rows
    fonted = body[:0x5ab28] + font + body[0x5c09c:]
    room = [[0x5ab28 + used_font, 0x5c09c]] if used_font < len(font) else []
    body = image(body, EXE, EXE_BASE, catalog[EXE], done, arena, out=fonted, free=room, locs=locs)
    body = bytearray(body)
    for at in EQUIP_X:  # equipment item names move right of "Weapon" / "Shield" (li reg,176 -> 188)
        require(u32(body, at - EXE_BASE) & 0xffe0ffff == 0x240000b0, f"equipment column at {at:#x}")
        body[at - EXE_BASE] = 188
    arena.data += bytes(-len(arena.data) % 4)
    overlay, entries = subs.code(ARENA + len(arena.data))
    arena.data += overlay
    subs.hook(body, entries)
    result[EXE] = patch_exe(disc, bytes(body), bytes(arena.data))

    # ROTENTRY.BIN holds a copy of every archive header
    rot = bytearray((build.DISC / "tree/ROTENTRY.BIN").read_bytes())
    for name, new in result.items():
        if name == EXE:
            continue
        old = (build.DISC / "tree" / name).read_bytes()
        size = u32(old, 0)
        at = rot.find(old[:size])
        require(at >= 0 and u32(new, 0) == size, f"{name}: header not in ROTENTRY.BIN")
        rot[at:at + size] = new[:size]
    result["ROTENTRY.BIN"] = bytes(rot)
    print(f"{len(done)} strings, {len(art)} pictures, {len(result)} files changed")
    return result
