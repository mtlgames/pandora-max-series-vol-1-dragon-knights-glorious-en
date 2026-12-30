"""Lossless source text and compiled script readers. Offsets are local to each unpacked file."""
from dataclasses import dataclass
from pathlib import Path
import re

from pandora import u32
from tbl import Table, TOKEN

ROOT = Path(__file__).resolve().parents[1]


def sjis_lines():
    for lead in (*range(0x81, 0xa0), *range(0xe0, 0xeb)):
        for trail in range(0x40, 0xfd):
            key = bytes((lead, trail))
            try:
                yield f"{key.hex()}={key.decode('cp932')}"
            except UnicodeDecodeError:
                continue


SJIS = list(sjis_lines())
GAME = Table((ROOT / "tbl/controls.tbl").read_text(encoding="utf8").splitlines() + SJIS)
PLAIN = Table(SJIS + [f"{b:02x}={chr(b)}" for b in range(32, 127)])
LEGACY = Table(SJIS + ["5E6D={caret_m}", "5E4D={caret_M}"])
LOOSE = {"WORLDMAP.DAT", "HARUKI_2.DAT", "HARUKI_3.DAT"}
EVENTS = {"EVENT00.DAT", "EVENT01.DAT", "EVENT02.DAT"}
RENDER_TAGS = {bytes.fromhex(s) for s in ("0b08", "0308", "e00f", "e121", "0508", "0208")}
KANA = re.compile(rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x7e\x80-\x96]){3,}")


@dataclass(frozen=True)
class Record:
    offset: int
    raw: bytes
    jp: str
    kind: str
    refs: tuple[int, ...] = ()  # offsets of pointer words, not their preceding tags


def require(condition, message):
    if not condition:
        raise ValueError(message)


def record(offset, raw, kind, refs=(), codec=GAME):
    jp, used = codec.decode(raw, length=len(raw))
    require(used == len(raw) and codec.encode(jp) == raw, f"{offset:#x}: roundtrip failed for {jp!r}")
    require(not re.search(r"\[[0-9A-F]{2}\]", jp), f"{offset:#x}: inspect unknown bytes in {jp!r}")
    return Record(offset, raw, jp, kind, refs)


def event_record(data):
    """Headerless DATA.GRP demo scripts. Two use ^m / ^M in place of binary controls."""
    legacy = data.startswith(b"\xf0\x02")
    ptr = 0x25 if legacy else 0x23
    pos = u32(data, ptr)
    require(data[ptr-6:ptr] == b"\x0b\x08\0\0\x09\x03" and pos == (0x34 if legacy else 0x30),
            "bad event pointer")
    if legacy:
        stop = data.index(0, pos)
        require(len(data) == (stop+4) & ~3, "unexpected data after legacy dialogue")
        return record(pos, data[pos:stop], "legacy", (ptr,), LEGACY)
    _, used = GAME.decode(data, pos)
    stop = pos+used-1
    require(data[stop:stop+4] == bytes(4) and len(data) == (stop+7) & ~3, "bad event trailer")
    return record(pos, data[pos:stop], "event", (ptr,))


def script_records(data):
    """Cover both pools including non-display strings and control-only records."""
    end = u32(data, 0)
    require(16 <= end < len(data) and (len(data)-4-end) % 32 == 0 and data[-4:] == bytes(4),
            "bad label table")
    labels = range(end, len(data)-4, 32)
    for pos in labels:
        require(0 in data[pos:pos+25] and data[pos+25:pos+28] == b"\x02\0\x01"
                and 16 <= u32(data, pos+28) < end, f"bad label at {pos:#x}")
    code_end = max(u32(data, pos+28) for pos in labels)
    # Search unaligned operands to the label table, not just the first 256 bytes after the last label.
    refs = {}
    for match in re.finditer(b"\x03", data[16:end-4]):
        ptr = match.start() + 17
        target = u32(data, ptr)
        if code_end < target < end:
            require(target not in refs, f"unexpected duplicate pointer to {target:#x}")
            refs[target] = ptr
    starts = sorted(refs)
    pool = starts[0]
    require(pool % 4 == 0 and max(refs.values())+4 <= pool, "bad pool boundary")
    require(not KANA.search(data, 16, pool), "possible inline text before pool")
    rendering = False
    for pos, stop in zip(starts, starts[1:] + [end]):
        ptr = refs[pos]
        tag = data[ptr-6:ptr-1]
        block = data[pos:stop]
        if tag[-1] == 9 and tag[:2] in RENDER_TAGS and not block.startswith(b"\\"):
            if not rendering:
                require(pos % 4 == 0, f"unaligned renderer pool {pos:#x}")
            rendering = True
            # Renderer records have four terminating zeros. Control args can themselves be zero.
            _, used = GAME.decode(block, maxlen=len(block))
            length = used-1
            require(block[length:length+4] == bytes(4), f"missing terminator at {pos:#x}")
            row = record(pos, block[:length], "render", (ptr,))
            if not TOKEN.sub("", row.jp):
                row = Record(pos, row.raw, row.jp, "control", row.refs)
            used = length+4
        else:
            require(not rendering, f"data inside renderer pool at {pos:#x}")
            length = block.index(0)
            raw = block[:length]
            if tag[-2:] == b"\x01\x5c":
                kind = "title_key"
            elif b"\\" in raw or raw in (b"NOMASK", b"MOVSMP.STR"):
                kind = "asset"
            else:
                require(not raw or tag[0] == 3, f"unknown data string at {pos:#x}")
                kind = "label" if raw else "empty"
            row = record(pos, raw, kind, (ptr,), PLAIN)
            used = length+1
        # Only the transitions to the renderer and label pools permit compiler alignment bytes.
        if used != len(block):
            next_render = stop != end and data[refs[stop]-6:refs[stop]-4] in RENDER_TAGS
            require((stop == end or (not rendering and next_render)) and
                    (pos + used + 3) & ~3 == stop, f"gap or overlap at {pos+used:#x} before {stop:#x}")
        yield row
