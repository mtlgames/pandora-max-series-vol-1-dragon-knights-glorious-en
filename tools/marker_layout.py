"""Associate source rows with game windows. Export both the boxes.py projection and VM widths."""
from bisect import bisect_right
import re

from dkg_text import LOOSE, ROOT, require
from extract import SCRIPT, original
from marker import EXE, OUT, TEMPLATES
from pandora import members, u32


def window_calls(data):
    """VM gosub 01 06 06 + signed displacement, relative to the end less the 16-byte header."""
    labels = {u32(data, p+28): data[p:p+25].split(b"\0")[0].decode("cp932")
              for p in range(u32(data, 0), len(data)-4, 32)}
    calls = {}
    for m in re.finditer(rb"\x01\x06\x06(....)", data[:u32(data, 0)], re.S):
        target = m.end()-16 + int.from_bytes(m[1], "little", signed=True)
        name = labels.get(target, "")
        if name.startswith(("DSP_WIN", "DSP_MSG", "DSP_TS", "DSP_TESTW", "DSP_TTW")):
            calls[m.start()] = name
    return calls


def operand(data, call, var):
    """Immediate assignments to E1 temporary registers, including +/- constant expressions."""
    prefix = bytes.fromhex("0108080807ffe1") + bytes([var]) + bytes.fromhex("00090908")
    pos = data.rfind(prefix, max(0, call-128), call)
    if pos < 0:
        return None
    arg = rb"(?:\x01..|\x00.)"
    m = re.compile(b"("+arg+b")(?:([\x0a\x0b])("+arg+b"))?\x09", re.S).match(data, pos+len(prefix))
    if not m:
        return None
    value = int.from_bytes(m[1][1:], "little")
    if m[2]:
        value += (1 if m[2] == b"\x0a" else -1) * int.from_bytes(m[3][1:], "little")
    return value


def vm_box(name, data, calls, ptr):
    tag, slot = data[ptr-6:ptr-4], data[ptr-3]
    offsets = list(calls)
    i = bisect_right(offsets, ptr)-1
    call = offsets[i] if i >= 0 else 0
    window = calls.get(call, "")
    if tag == b"\xe1\x21":
        return "location", None
    if tag in (b"\x03\x08", b"\x05\x08"):
        if window == "DSP_TESTW":
            return "exam", None
        if window == "DSP_TSWTS2":
            return "bag", None
        if window.startswith("DSP_TSW"):
            if window in ("DSP_TSW2", "DSP_TSW"):
                return "framed_choice", 208-32
            w = operand(data, call, 2 if window == "DSP_TSW6" else 1)
            # Two 16px lead cells contain the selection arrow and jewel.
            return "framed_choice", w-32 if w and w > 32 else None
        if name in ("MAIN.DAT", "ARBEIT.DAT"):
            return "menu", None
        return "list", None
    require(tag == b"\x0b\x08", f"unclassified display opcode {name}:{ptr:x}")
    if name == "TI02_00.DAT":
        return "bonus", None
    if name in ("SISYA_Y.DAT", "RUB_Y.DAT"):
        return "narration", None
    if slot == 1:
        if name == "ARBEIT.DAT":
            return "narration", None
        return ("notice_double" if operand(data, call, 0) in (32, 40) else "notice"), None
    if slot == 2:
        if window == "DSP_TTW":
            return "prompt", operand(data, call, 2)
        return "banner", None
    if window == "DSP_MSG":
        return "narration", None
    return "dialogue", None


def layouts(name, pos, kind, refs, vm):
    if kind == "render":
        group, cap = vm_box(name, *vm, refs[0])
        yield group, cap
        return
    if kind in ("event", "legacy"):
        yield "dialogue", None
    elif kind in ("item", "skill"):
        for field in sorted({p % 8 for p in refs}):
            require(field in (0, 4), "misaligned item/skill pointer")
            if field:
                yield "detail", None
                if kind == "item":
                    yield "shop_detail", None
                else:
                    yield "battle_detail", None
            else:
                yield "inventory", None
                yield "shop_list" if kind == "item" else "attack_list", None
    elif kind in ("character", "enemy"):
        if kind == "character":
            yield "character", None
        if kind == "enemy" or any(0x69838 <= p < 0x698e8 for p in refs):
            yield "battle_log", None
    elif kind == "battle":
        yield "battle_log" if name == EXE else "dialogue", None
    elif kind in ("title", "title_key", "chapter"):
        yield "chapter", None
    elif kind == "name":
        yield "instructions" if pos == 0xe71 else "confirm", None
    elif kind == "labyrinth":
        if pos in (0x204, 0x210, 0x488, 0x4a0):
            yield "maze_clock", None
        elif pos < 0x418:
            yield "maze_help", None
        else:
            yield "maze_prompt" if pos == 0x418 else "maze_choice", None
    elif kind == "save":
        if pos <= 0x6a72e:
            yield "card_menu", None
        elif pos == 0x6aad9:
            yield "slot", None
        else:
            yield "card_dialogue", None
    elif kind == "equipment":
        yield "category" if pos in (0xce4, 0xcf0) else "equipment", None
    elif kind == "status":
        yield "experience" if pos == 0xaf4 else "status", None
    elif kind == "camp":
        yield "camp" if pos == 0x598 else "camp_stats", None
    elif kind in ("recovery", "item_help"):
        yield "detail", None
    elif kind == "shop":
        yield "stock" if pos == 0x2a4 else "shop_detail", None
    elif kind == "casino":
        yield "slot_counter" if name == "SLOT.BIN" and pos <= 0x1cc else "casino", None
    elif kind == "result":
        yield "dialogue", None
    else:
        yield kind, None


def visible(text):
    def part(m):
        op, arg = m.groups()
        if op in ("nl", "page", "clear", "xy", "xy16", "caret_m", "caret_M"):
            return r"\n"
        if op in ("given", "givenVar", "family", "familyVar"):
            return "W"*8
        if op in ("number", "zero", "decimal"):
            return "9"*((int(arg, 16) & 15) or 5)
        if op == "string":
            return "W"*16
        return ""
    return re.sub(r"\{(\w+)(?::(\w+))?\}", part, text)


def export():
    files = dict(members(original("SYSD.GRP")))
    files.update((n, b) for n, b in members(original("DATA.GRP")) if n in LOOSE)
    boxes = {}
    for line in (ROOT/"docs/boxes.tsv").read_text(encoding="utf8").splitlines()[1:]:
        group, wrap, px, shot, note = line.split("\t")
        require(group not in boxes and wrap == "px" and int(px) > 0 and note, line)
        boxes[group] = int(px)
    rows = ["id\tgroup\tjp\ten"]
    caps = ["id\tgroup\tmax_px"]
    skipped = set()
    marked = {line.split("\t")[0] for line in (OUT/"index.tsv").read_text(encoding="utf8").splitlines()[1:]}
    groups = set()
    for path in sorted(SCRIPT.glob("*.tsv")):
        name = path.stem
        vm = (files[name], window_calls(files[name])) if name in files and name != "TITLE.TXT" else None
        for line in path.read_text(encoding="utf8").splitlines()[1:]:
            sid, kind, refs, dup, jp, en, size = line.split("\t")
            if sid in TEMPLATES:
                skipped.add(sid)
                continue
            marked.remove(sid)
            if kind in ("debug", "card_title"):
                continue  # printf diagnostics and BIOS metadata have no game window
            pointers = [int(p, 16) for p in refs.split(",") if p]
            matches = list(layouts(name, int(sid[-6:], 16), kind, pointers, vm))
            require(matches, f"no layout for {sid}")
            for i, (group, limit) in enumerate(matches, 1):
                groups.add(group)
                key = sid if i == 1 else f"{sid}#{i}"
                rows.append("\t".join((key, group, visible(jp), visible(en))))
                caps.append(f"{key}\t{group}\t{limit or boxes[group]}")
    require(skipped == TEMPLATES and not marked, "marker and extraction coverage differ")
    require(groups == boxes.keys(), f"unused groups: {boxes.keys()-groups}")
    (OUT/"text.tsv").write_text("\n".join(rows)+"\n", encoding="utf8")
    (OUT/"limits.tsv").write_text("\n".join(caps)+"\n", encoding="utf8")
    return boxes
