"""Work lists for the graphics agents: every image of the survey (docs/re/graphics.md) by group.

    python -X utf8 tools/gfx_groups.py          work/gfx/GROUP.txt (image, size, bits, colours) and the originals as PNG
    python -X utf8 tools/gfx_groups.py --check  every surveyed image has a row in its gfx/GROUP.tsv
"""
import re
import sys

import gfx

# group: (container, pattern of members, TIM numbers or None)
GROUPS = {
    "cards": [("GRAPH.GRP", r"N(80[1-4]|81[0-8])\.DIV", None)],
    "ui": [("DKGT.BIN", r"(AP0234|AP_[014]|LAST)\.TIM", None), ("GRAPH.GRP", r"(WINDOW0[457]|N-82[78])\.DIV", None),
           ("SYSG.GRP", r"WARNING\.TIM", None), ("DACT.BIN", r"EXPLAIN2?\.TIM", None), ("MMG.BIN", r"BJ\.BIN", (10, 11))],
    "motto": [("DKGT.BIN", r"CLIP_8\.TIM", None), ("DKGD.BIN", r"000[789]\.TIM", None)],
    "omake": [("DKGT.BIN", r"OMAKEICO\.FUS", (0, 1, 2, 5)), ("DKGT.BIN", r"(AP0[6-9]|AP1[06-9]|AP20|POSTER|B165)\.TIM", None),
              ("DKGT.BIN", r"YOKOKUP\.FUS", range(10))],
    "gocha": [("GRAPH.GRP", r"M0[01][1-5]_0\.DIV", None)],
    "intro": [("DKGD.BIN", r"(S\d\d\d|F00\d|Y00[13]|YFONT|D011)\.TIM", None)],
    "sisya": [("DATA.GRP/SISYA0[012].PCK", r"(ymoji\d+|sishalg)\.div", None),
              ("DATA.GRP/RUB02.PCK", r"ymoji24\.div", None), ("GRAPH.GRP", r"YMOJI24\.DIV", None)],
    "rubbish": [("GRAPH.GRP", r"LL(\d\d(改)?|_4[1-5](_\d+)?)\.DIV", None)],
    "catch": [("DKGD.BIN", r"(CATCH|CYOKOKU\w|LO000)\.TIM", None)],
    "sanagi": [("DKGD.BIN", r"Y00\d\d\.TIM", None), ("DKGD.BIN", r"(MS|YAM)\.FUS", range(99))],
    # missed by the phase 1 survey, found by looking at every decoded image
    "sfx": [("GRAPH.GRP", r"(KE00[34]|KK0(0[15-9]|1[0234]|2[56]|3[013-6]|5[346]|6[23]))_0\.DIV", None),
            ("GRAPH.GRP", r"LO031\.DIV", None)],
    "logos": [("DKGT.BIN", r"(AP00|DKG640)\.TIM", None), ("DKGD.BIN", r"(Y002|TIT|DR0[04]_0)\.TIM", None),
              ("DATA.GRP/HARUKI_2.PCK", r"N-827\.DIV", None), ("DATA.GRP/D_HOLY.PCK", r"N-828\.DIV", None)],
    "risutora": [("DKGD.BIN", r"(LI0\d\d|TITL|WINL)\.TIM", None), ("DKGD.BIN", r"(LIFONT[AB]?|LAFONT)\.FUS", range(99))],
}


def images(group):
    for where, pattern, numbers in GROUPS[group]:
        top, _, inner = where.partition("/")
        spots = [(f"{top}/{n}", dict(gfx.members(d))) for n, d in gfx.archive(top).items() if re.fullmatch(inner, n, re.I)] \
            if inner else [(top, gfx.archive(top))]
        for place, files in spots:
            for name, data in files.items():
                if re.fullmatch(pattern, name, re.I):
                    if numbers is None:
                        yield f"{place}/{name}"
                    else:
                        yield from (f"{place}/{name}#{i}" for i in range(len(gfx.tims(data))) if i in numbers)


def main(argv):
    missing = 0
    for group in GROUPS:
        names = list(images(group))
        if argv == ["--check"]:
            path = gfx.ROOT / f"gfx/{group}.tsv"
            have = {r["image"] for r in gfx.rows(group)} if path.exists() else set()
            if lost := [n for n in names if n not in have]:
                missing += len(lost)
                print(f"{group}: {len(lost)} images without a row: {lost[:6]}")
            continue
        lines = []
        for name in names:
            p = gfx.Picture(gfx.source(name))
            gfx.original(name)
            lines.append(f"{name}\t{p.w}x{p.h}\t{p.bpp} bit\t{len({c for c in p.pixels})} colours used\t"
                         f"work/gfx/jp/{gfx.png(name)}")
        path = gfx.ROOT / f"work/gfx/{group}.txt"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print(group, len(names))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
