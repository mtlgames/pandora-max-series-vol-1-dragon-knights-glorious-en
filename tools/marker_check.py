"""Rebuild the phase 5 disc, exercise its renderer, and run the measured width gate."""
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import subprocess
import sys

from dkg_text import ROOT, require
from english_font import LATIN, PRINTABLE, width
from marker import OUT
from marker_layout import export

ROM = "build/dkg_marker.cue"
SKILL = "tools/skill.py"
WARP = "tools/debug/warp.lua"
EXTRA = {
    # Times after the cold warp, including any menu sequence from warp.lua.
    "formation": ("dungeon_sahagin", 1700, "360 -;8 triangle;90 -;8 up;36 -;8 circle"),
    "camp": ("dungeon_sahagin", 1400, "360 -;8 triangle"),
    "items": ("camp_items", 1750, "140 -;8 down;50 -;8 circle;100 -;8 circle"),
    "attack": ("battle_normal", 1800, "380 -;8 circle;70 -;8 circle"),
    "result": ("battle_normal", 4000, "360 -;" + "8 circle;60 -;"*32),
    "maze": ("mini_maze3d", 2180, "850 -;12 triangle;88 -;8 select"),
    "maze_help": ("mini_maze3d", 2120, "850 -;12 square"),
    "bonus": ("gochachiru", 2780, "710 -;8 circle;400 -;8 circle"),
    "confirm": ("name_entry", 1490, "340 -;8 cross;50 -;8 circle;80 -;8 start"),
    "card": ("save_menu", 1480, "350 -;8 circle"),
    "gallery": ("omake_gallery", 1900, "440 -;8 circle"),
    "trailer": ("demo_opening", 2700, ""),
    "bag": ("ch1_bag", 1400, "300 -;8 circle"),
    "prompt": ("ch1_prompt", 1400, ""),
    "decide": ("ch1_decide", 1400, ""),
}


def run(*args):
    subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=ROOT, check=True)


def extra(key):
    scene, frames, inputs = EXTRA[key]
    run(SKILL, "emu.py", ROM, "--out", OUT/"extra"/key, "--frames", frames,
        "--script", WARP, "--var", f"SCENE='{scene}'", "--var", "BOX_TRACE=1",
        "--var", f"EXTRA_KEYS='{inputs}'", "--debugger", "--shot-every", 200)


def extras():
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(extra, EXTRA))


def exact(pixels):
    # W is 7 pixels, I is 5, and | is 3. Include the one-pixel pen step.
    if not pixels % 2:
        return "E" + exact(pixels-7)
    for i in range(pixels//8, -1, -1):
        for j in range(4):
            for k in range(4):
                s = "W"*i + "I"*j + "|"*k
                if width(s) == pixels:
                    return s
    raise ValueError(f"no exact test line for {pixels}")


def viewer():
    nl = b"\x01\x07"
    ascii_lines = [PRINTABLE[:32], PRINTABLE[32:64], PRINTABLE[64:], "iW  Wi!  LL RR !! !? __"]
    data = nl.join(s.encode() for s in ascii_lines)
    edge = nl.join([exact(289).encode()]*3 + [exact(269).encode()])
    # Resuming the renderer after a wait leaves the cursor in place. Clear
    # explicitly, as the viewer bypasses the normal input/advance handler.
    cases = {"ascii": data, "pages": edge + b"\x01\x05\x01\x08" + edge,
             "lookahead": b"\x02\x01\x03Test 123 \x01\x02OK \x02\x1b\x00 end"}
    index = {sid: bytes.fromhex(raw) for sid, _, _, raw in
             (line.split("\t") for line in (OUT/"index.tsv").read_text(encoding="utf8").splitlines()[1:])}
    cases.update(location=index["D_HOLY.WDT_00306E"], stats=index["SLPS_023.91_005660"][:12],
                 partner=index["ADVMAIN.BIN_000620"]+b" "+index["ADVMAIN.BIN_000820"])
    caps = {int(line.split("\t")[2]) for line in (OUT/"limits.tsv").read_text().splitlines()[1:]}
    # Exercise every VWF width up to the live dialogue canvas. The next letter
    # must land at x=0 on the next line, never disappear behind the right edge.
    for cap in sorted(caps):
        if 15 <= cap <= 289:
            cases[f"edge{cap}"] = (exact(cap)+"W").encode()
    queue = OUT/"probes.tsv"
    queue.write_text("".join(f"{key}\t{raw.hex()}\n" for key, raw in cases.items()), encoding="utf8")
    run("tools/debug/strview.py", "--rom", ROM, "--queue", queue, "--out", OUT/"viewer", "--probe-widths")
    ink = defaultdict(list)
    log = (OUT/"viewer/log.txt").read_text()
    require(f"STRVIEW_DONE count {len(cases)} " in log and "MISSING" not in log, "incomplete glyph probe")
    for line in log.splitlines():
        if line.startswith("INK "):
            _, key, page, y, x = line.split()
            ink[key, int(page)].append((int(y), int(x)))
    for i, key in enumerate(cases, 1):
        require(ink[key, 1] and (OUT/f"viewer/sv_{i:04}_{key}_p1.png").is_file(), f"missing {key}")
        if key.startswith("edge"):
            cap = int(key[4:])
            require(ink[key, 1][-2:] == [(0, cap), (18, 7)], f"{key}: edge or wrap mismatch")
    expected = [(18*i, width(s[:j])) for i, s in enumerate(ascii_lines) for j in range(1, len(s)+1)]
    require(ink["ascii", 1] == expected, "ASCII pen trace differs from font metrics")
    for page in (1, 2):
        ends = {y: x for y, x in ink["pages", page]}
        require(ends == {0: 289, 18: 289, 36: 289, 54: 269}, f"page {page} clipped: {ends}")
    print(f"{len(cases)-6} exact width tests + ASCII, variable, paging and three field probes passed")


def main():
    run("tools/extract.py", "--check")
    run("tools/build.py", "--marker")
    run(SKILL, "emu.py", ROM, "--frames", 900, "--out", OUT/"smoke", "--smoke")
    export()
    (OUT/"widths.tsv").write_text("".join(f"{c}\t{a+1}\n" for c, (_, a, _) in LATIN.items()), encoding="utf8")
    viewer()
    run(SKILL, "scene_states.py", "regen", "tools/debug/scenes.tsv", "--rom", ROM, "--warp", WARP,
        "--out", OUT/"tour", "--var", "BOX_TRACE=1", "--debugger", "--jobs", 4)
    extras()
    logs = [*sorted((OUT/"tour/_run").glob("*/log.txt")), *(OUT/"extra"/k/"log.txt" for k in EXTRA)]
    for path in logs:
        log = path.read_text()
        require("MISSING" not in log, f"{path}: missing glyph")
        if path.parent.name in ("shop_buy", "shop_sell"):
            require("0217058078021702" in log, f"{path}: broken price/stock format")
        if path.parent.name in EXTRA:
            require("DRAW " in log, f"{path}: did not draw text")
    run(SKILL, "boxes.py", OUT/"text.tsv", "docs/boxes.tsv")


if __name__ == "__main__":
    main()
