"""The RISUTORA.STR subtitle overlay: cue bitmaps (in the unused overlay DKGM_O.BIN) and the hooks that draw them."""
from pathlib import Path
from struct import pack, unpack_from
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import build
import marker
from dkg_text import require

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "fonts/LiberationSansNarrow-Bold.ttf"
WIDTH, HEIGHT, LINE = 320, 239, 17
# call site in the decompressed EXE -> (label in subs.asm, original target)
HOOKS = {0x800175a0: (0, 0x80025280), 0x80025774: (1, 0x800691fc), 0x8002552c: (2, 0x80068ca0),
         0x800256b4: (3, 0x8004de64)}


def cue_picture(text):
    """2-bit levels: 0 clear, 1 soft shadow, 2 outline, 3 letter. `|` breaks the line."""
    lines = text.split("|")
    size = (WIDTH, LINE * len(lines) + 6)
    font = ImageFont.truetype(str(FONT), 16)
    ink = Image.new("L", size)
    draw = ImageDraw.Draw(ink)
    for i, line in enumerate(lines):
        require(draw.textlength(line, font=font) <= WIDTH - 8, f"cue too wide: {line!r}")
        draw.text((WIDTH // 2, 2 + LINE * i), line, font=font, fill=255, anchor="ma")
    letter = ink.point(lambda v: 255 if v >= 128 else 0)
    outline = letter.filter(ImageFilter.MaxFilter(5))  # 2 px on every side
    shadow = ImageChops.offset(outline, 2, 2)
    out = Image.new("L", size)
    out.paste(1, mask=shadow)
    out.paste(2, mask=outline)
    out.paste(3, mask=letter)
    return out


def cue_file():
    rows = [r.split("\t") for r in (ROOT / "tbl/risutora_subs.tsv").read_text(encoding="utf-8").splitlines()[1:]]
    table, bitmaps = bytearray(pack("<I", len(rows))), bytearray()
    start = 4 + 12 * len(rows)
    for first, last, place, _, en, _ in rows:
        picture = cue_picture(en)
        top = 6 if place == "top" else HEIGHT - 6 - picture.height
        px = picture.tobytes()
        table += pack("<HHHHI", int(first), int(last), top, picture.height, start + len(bitmaps))
        bitmaps += bytes(px[i] | px[i+1] << 2 | px[i+2] << 4 | px[i+3] << 6 for i in range(0, len(px), 4))
    out = bytes(table + bitmaps)
    require(len(out) <= 0x14000,f"cue bitmaps reach the stack: {len(out)}")
    return out


def code(address):
    """subs.asm assembled at `address`, and the addresses of its four entry points."""
    marker.OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=marker.OUT) as tmp:
        sym = Path(tmp) / "subs.sym"
        build.run(ROOT / "tools/armips/armips.exe", ROOT / "tools/asm/subs.asm", "-erroronwarning",
                  "-equ", "CODE", f"0x{address:x}", "-sym", sym, cwd=tmp)
        labels = {name.split(",")[0].lower(): int(at, 16) for at, name in
                  (line.split()[:2] for line in sym.read_text().splitlines() if line.startswith("8"))}
        return (Path(tmp) / "subs.bin").read_bytes(), [labels[n] for n in ("start", "frame", "decode", "blend")]


def hook(body, entries):
    """Point the four calls in the decompressed EXE body at the overlay."""
    for site, (index, target) in HOOKS.items():
        at = site - 0x80010000
        require(unpack_from("<I", body, at)[0] == 0x0c000000 | (target & 0x3ffffff) >> 2,
                f"unexpected call at {site:#x}")
        body[at:at+4] = pack("<I", 0x0c000000 | (entries[index] & 0x3ffffff) >> 2)
