"""Gocha Village bonus episode titles: two titles cut into five pieces each (white letters, thick blue outline).

    python -X utf8 tools/gfx_gocha.py    -> gfx/out/gocha/

The pieces share one size and baseline, so the words line up however the game sets them side by side.
"""
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

from gfx import OUT, ROOT, original, png, rows

SCALE = 8
SIZE = 21          # font pixels in the picture
LINE = 2.5         # outline width in picture pixels
BASE = 3           # baseline, pixels above the bottom edge


def colours(im):
    """The picture's own white and outline blue."""
    seen = Counter(c[:3] for c in im.getdata() if c[3])
    white = max(seen, key=sum)
    blue = max((c for c in seen if c[2] > c[0] + 80), key=seen.get)
    return white, blue


def mask(text, font, size, x, base, stroke):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).text((x, base), text, font=font, fill=255, anchor="ls", stroke_width=stroke, stroke_fill=255)
    return m


def piece(name, text, align):
    jp = original(name)
    w, h = jp.size
    white, blue = colours(jp)
    font = ImageFont.truetype(str(ROOT / "fonts/LilitaOne-Regular.ttf"), SIZE * SCALE)
    stroke = round(LINE * SCALE)
    left, _, right, _ = font.getbbox(text, stroke_width=stroke, anchor="ls")
    wide = right - left
    # wider than the piece: condense the letters
    big = (max(wide, w * SCALE), h * SCALE)
    slack = big[0] - wide
    # Pull right/left pieces 2px closer to the join so "Chill-chan" has no extra blue-border gap
    x = {"left": -2 * SCALE, "right": slack + 2 * SCALE, "center": slack // 2}[align] - left
    base = (h - BASE) * SCALE
    fill = mask(text, font, big, x, base, 0).resize((w, h), Image.BOX)
    edge = mask(text, font, big, x, base, stroke).resize((w, h), Image.BOX)
    out = Image.composite(Image.new("RGB", (w, h), white), Image.new("RGB", (w, h), blue), fill).convert("RGBA")
    solid = edge.point(lambda a: 255 if a >= 110 else 0)
    # the counters of e, a and o are too small to show the background: fill what the edge cannot reach
    outside = Image.new("L", (w + 2, h + 2), 0)
    outside.paste(solid, (1, 1))
    ImageDraw.floodfill(outside, (0, 0), 128)
    out.putalpha(outside.crop((1, 1, w + 1, h + 1)).point(lambda a: 0 if a == 128 else 255))
    return out


if __name__ == "__main__":
    (OUT / "gocha").mkdir(parents=True, exist_ok=True)
    for row in rows("gocha"):
        piece(row["image"], row["en"], row["align"]).save(OUT / "gocha" / png(row["image"]))
