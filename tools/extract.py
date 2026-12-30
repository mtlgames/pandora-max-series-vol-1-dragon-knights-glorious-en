"""Extract the original Japanese. --write creates missing TSVs only. --check never edits script/."""
import argparse
from collections import Counter
import hashlib

import build
import check_rom
from dkg_text import EVENTS, KANA, LOOSE, ROOT, PLAIN, event_record, record, require, script_records
from pandora import executable, members, u32
from static_text import static_records

# Pin the cached inputs from the verified identity build as well as checking the original dump.
INPUTS = {
    "DATA.GRP": "8fcd9cbe310cbff2e45c19f8453079f4ca09c5f2",
    "SYSD.GRP": "0f88e28baa1b97c2878f8eadedc6500eae491f10",
    "SLPS_023.91": "0a809c813786f37c81c1937c503e7c0eb8af6272",
    "OVERLAY.GRP": "a43d65a1696fac2d5e12a943768c8a1ced9ac69f",
}
NON_TEXT = {"asset", "label", "empty", "control", "spacing", "clock"}
HEADER = "id\tkind\trefs\tdup\tjp\ten\tbytes"
SCRIPT = ROOT / "script"


def original(name):
    data = (build.DISC / "tree" / name).read_bytes()
    require(hashlib.sha1(data).hexdigest() == INPUTS[name], f"wrong or modified work/disc/tree/{name}")
    return data


def titles(data):
    pos = 0
    while data[pos:] != b"EOF\r\n":
        stop = data.index(b"\r\n", pos)
        require(stop > pos, f"empty title at {pos:#x}")
        yield record(pos, data[pos:stop], "title", codec=PLAIN)
        pos = stop+2


def scripts(sysd, archive):
    files = {k: v for k, v in sysd.items() if k.endswith((".DAT", ".WDT")) and k != "DEFANI.DAT"}
    require(len(files) == 120, "unexpected SYSD script inventory")
    mirrors, events = {}, {}
    for name, data in members(archive):
        if name in LOOSE:
            files[name] = data
        elif name in EVENTS:
            events[name] = [event_record(data)]
        else:
            children = members(data) if name.endswith(".PCK") else [(name, data)]
            for child, raw in children:
                if child.upper().endswith(".WDT"):
                    mirrors[child.upper()] = raw
                elif child.upper().endswith((".DAT", ".INI", ".MAP", ".RTD")):
                    require(not KANA.search(raw), f"{name}/{child}: possible missed script")
    require(events.keys() == EVENTS, "missing headerless events")
    require(len(files) == 123 and len(mirrors) == 5, "unexpected DATA script inventory")
    for name, data in mirrors.items():
        end = u32(data, 0)
        require(data[:end] == files[name][:end], f"{name} mirror bytecode or pool differs")
        require(list(script_records(data)) == list(script_records(files[name])), f"{name} mirror mismatch")
    return files, events


def sources():
    sysd = dict(members(original("SYSD.GRP")))
    title = list(titles(sysd["TITLE.TXT"]))
    require(len(title) == 110, "title index changed")
    yield "TITLE.TXT", title
    counts = Counter()
    files, events = scripts(sysd, original("DATA.GRP"))
    yield from events.items()
    for name, data in sorted(files.items()):
        try:
            rows = list(script_records(data))
        except ValueError as error:
            raise ValueError(f"{name}: {error}") from error
        counts.update(r.kind for r in rows)
        yield name, rows
    require(counts == Counter(render=10414, control=2449, asset=11265, label=1823, empty=563, title_key=93),
            f"unexpected VM coverage: {counts}")
    print("123 scripts + 5 PCK mirrors, 26,607 pool records, 3 headerless events, 110 titles")
    main = "SLPS_023.91"
    rows = list(static_records(main, executable(original(main))))
    require(len(rows) == 792, "EXE text inventory changed")
    yield main, rows
    overlay = dict(members(original("OVERLAY.GRP")))
    counts = {name: list(static_records(name, raw)) for name, raw in overlay.items()}
    require(len(counts) == 14 and sum(map(len, counts.values())) == 185, "overlay text inventory changed")
    yield from counts.items()
    print("792 EXE records, 185 overlay records, all 14 overlays scanned")


def documents():
    keys = {}
    for name, rows in sources():
        lines = [HEADER]
        for row in rows:
            if row.kind in NON_TEXT:
                continue
            sid = f"{name}_{row.offset:06X}"
            dup = ""
            if row.kind == "title":
                keys.setdefault(row.raw, sid)
            if row.kind in ("title", "title_key"):
                dup = keys[row.raw] if keys[row.raw] != sid else ""
            refs = ",".join(f"{ptr:06X}" for ptr in row.refs)
            lines.append("\t".join([sid, row.kind, refs, dup, row.jp, "", str(len(row.raw))]))
        if len(lines) > 1:
            yield f"{name}.tsv", lines


def check_lines(path, expected):
    lines = path.read_text(encoding="utf8").splitlines()
    require(len(lines) == len(expected) and lines[0] == HEADER, f"{path}: wrong header or row count")
    for lineno, (line, want) in enumerate(zip(lines[1:], expected[1:]), 2):
        fields = line.split("\t")
        require(len(fields) == 7, f"{path}:{lineno}: expected 7 TSV columns")
        fields[5] = ""  # EN belongs to the translators. All other fields reproduce the original.
        require("\t".join(fields) == want, f"{path}:{lineno}: original differs ({want.split()[0]})")


def verify(write=False):
    check_rom.check()
    build.unpack()
    docs = dict(documents())
    if write:
        SCRIPT.mkdir(exist_ok=True)
    for name, lines in docs.items():
        path = SCRIPT / name
        if write and not path.exists():
            with path.open("x", encoding="utf8", newline="\n") as out:
                out.write("\n".join(lines) + "\n")
        check_lines(path, lines)
    extra = {p.name for p in SCRIPT.glob("*.tsv")} - docs.keys()
    require(not extra, f"unexpected script files: {sorted(extra)}")
    total = sum(len(lines)-1 for lines in docs.values())
    print(f"roundtrip and coverage OK: {total:,} translation rows in {len(docs)} TSVs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    verify(parser.parse_args().write)
