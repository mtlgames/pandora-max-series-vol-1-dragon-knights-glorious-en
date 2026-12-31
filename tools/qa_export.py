"""Export build/text.tsv, build/strings.tsv, and build/script_queue.tsv for Phase 8/9 QA gates.

    python -X utf8 tools/qa_export.py

Writes:
  build/text.tsv          id<TAB>group<TAB>jp<TAB>en  (for boxes.py and qa_gate.py --export)
  build/strings.tsv       id<TAB>hex_id               (for textcover.py and qa_gate.py --strings)
  build/script_queue.tsv  hex_id<TAB>hex_bytes<TAB>id (all compiled script render strings from the build, for strview)
  build/script_map.tsv    script<TAB>new_off<TAB>hex_id<TAB>id (for live gameplay textcover logging)
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import insert  # noqa: E402
import marker_layout  # noqa: E402
from dkg_text import LOOSE, require  # noqa: E402
from extract import SCRIPT, original  # noqa: E402
from marker import TEMPLATES  # noqa: E402
from pandora import members  # noqa: E402

BUILD = ROOT / "build"


def export_text() -> None:
    """Write build/text.tsv (same projection as marker_layout, without needing work/marker/index.tsv)."""
    files = dict(members(original("SYSD.GRP")))
    files.update((n, b) for n, b in members(original("DATA.GRP")) if n in LOOSE)
    boxes = {}
    for line in (ROOT / "docs/boxes.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        group, wrap, px, shot, note = line.split("\t")
        require(group not in boxes and wrap == "px" and int(px) > 0 and note, line)
        boxes[group] = int(px)
    rows = ["id\tgroup\tjp\ten"]
    groups = set()
    for path in sorted(SCRIPT.glob("*.tsv")):
        name = path.stem
        vm = (files[name], marker_layout.window_calls(files[name])) if name in files and name != "TITLE.TXT" else None
        for line in path.read_text(encoding="utf-8").splitlines()[1:]:
            sid, kind, refs, dup, jp, en, size = line.split("\t")
            if sid in TEMPLATES or kind in ("debug", "card_title"):
                continue
            pointers = [int(p, 16) for p in refs.split(",") if p]
            matches = list(marker_layout.layouts(name, int(sid[-6:], 16), kind, pointers, vm))
            require(matches, f"no layout for {sid}")
            for i, (group, _) in enumerate(matches, 1):
                groups.add(group)
                key = sid if i == 1 else f"{sid}#{i}"
                rows.append("\t".join((key, group, marker_layout.visible(jp), marker_layout.visible(en))))
    require(groups == boxes.keys(), f"unused groups: {boxes.keys() - groups}")
    BUILD.mkdir(exist_ok=True)
    (BUILD / "text.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"build/text.tsv: {len(rows) - 1} placements across {len(groups)} groups")


UNSHOWN_REASONS = {
    "debug": "printf diagnostic message, never passed to the on-screen text renderer (docs/re/extraction.md)",
    "card_title": "PS1 BIOS memory-card header title at 0x8006C99C, shown only by the PS1 BIOS card manager",
    "title_key": "script opcode 01 5C lookup key matched against TITLE.TXT, not rendered directly",
    "event": "unreferenced legacy headerless demo file DATA.GRP/EVENT01.DAT (docs/re/extraction.md)",
    "legacy": "unreferenced legacy headerless demo file DATA.GRP/EVENT00/02.DAT using ^m/^M format (docs/re/extraction.md)",
}


def export_strings(locs=None) -> None:
    """Write build/strings.tsv, build/script_queue.tsv, build/static_queue.tsv, and build/script_map.tsv."""
    if locs is None:
        locs = {}
        insert.files(locs=locs)

    # Read original kind per sid from script/*.tsv so image() relocated rows keep their true kind
    orig_kind = {}
    for path in sorted(SCRIPT.glob("*.tsv")):
        for line in path.read_text(encoding="utf-8").splitlines()[1:]:
            r = line.split("\t")
            orig_kind[r[0]] = r[1]

    strings_lines = ["# id\thex_id"]
    queue_lines = []
    static_lines = []
    map_lines = ["# script\toffset\thex_id\tid"]
    waive_lines = ["# id\treason"]
    next_script_id = 0x20000001

    for sid in sorted(locs):
        name, loc, raw, _ = locs[sid]
        kind = orig_kind.get(sid, "render")
        if name == insert.EXE:
            code = loc  # exact runtime RAM address 0x80xxxxxx
        elif name in insert.OVL_IDS:
            if loc >= insert.OVL_BASE:
                code = (insert.OVL_IDS[name] << 24) | (loc & 0xFFFFFF)
            else:
                code = loc  # moved into shared EXE arena 0x8008xxxx
        else:
            code = next_script_id
            next_script_id += 1
            if name != "TITLE.TXT" and not name.startswith("EVENT") and kind == "render":
                queue_lines.append(f"{code:08X}\t{raw.hex()}\t{sid}")
                map_lines.append(f"{name}\t{loc:06X}\t{code:08X}\t{sid}")

        strings_lines.append(f"{sid}\t{code:08X}")
        if kind in UNSHOWN_REASONS:
            waive_lines.append(f"{sid}\t{UNSHOWN_REASONS[kind]}")
        elif name in (insert.EXE, "TITLE.TXT") or name in insert.OVL_IDS:
            static_lines.append(f"{code:08X}\t{raw.hex()}\t{sid}")

    BUILD.mkdir(exist_ok=True)
    (BUILD / "strings.tsv").write_text("\n".join(strings_lines) + "\n", encoding="utf-8")
    (BUILD / "script_queue.tsv").write_text("\n".join(queue_lines) + "\n", encoding="utf-8")
    (BUILD / "static_queue.tsv").write_text("\n".join(static_lines) + "\n", encoding="utf-8")
    (BUILD / "script_map.tsv").write_text("\n".join(map_lines) + "\n", encoding="utf-8")
    (ROOT / "docs/text_unshown.tsv").write_text("\n".join(waive_lines) + "\n", encoding="utf-8")
    print(f"build/strings.tsv: {len(strings_lines) - 1} strings ({len(queue_lines)} scripts, {len(static_lines)} static, {len(waive_lines) - 1} waived)")


def main() -> int:
    export_text()
    export_strings()
    return 0


if __name__ == "__main__":
    sys.exit(main())
