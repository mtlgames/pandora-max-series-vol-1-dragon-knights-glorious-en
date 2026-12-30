"""The three small motto cards: the brush lettering of N810-N812, thickened so it survives 1-bit edges.

    python -X utf8 tools/gfx_motto.py      rebuild DKGD.BIN 0007-0009 into gfx/out/motto/
(CLIP_8 has a font in gfx/motto.tsv: python -X utf8 tools/gfx.py draw motto)
"""
from PIL import Image, ImageDraw, ImageFont

from gfx import OUT, ROOT, original, png

SCALE, SIZE, BOLD = 8, 18, 1  # supersampling, font size on screen, extra weight in 1/8 px
CUT = 128  # coverage from which a pixel is bright red; the darker red takes the half below
CARDS = {"0007": "Only on dragonback", "0008": "does a man awaken", "0009": "the true man within"}
RED, SHADE = (255, 0, 0, 255), (189, 0, 0, 255)


def card(number, text):
    name = f"DKGD.BIN/{number}.TIM"
    w, h = original(name).size
    f = ImageFont.truetype(str(ROOT / "fonts/KaushanScript-Regular.ttf"), SIZE * SCALE)
    l, t, r, b = f.getbbox(text, stroke_width=BOLD)
    m = Image.new("L", (r - l, b - t))
    ImageDraw.Draw(m).text((-l, -t), text, font=f, fill=255, stroke_width=BOLD, stroke_fill=255)
    width = min(w, round(m.width / SCALE))
    m = m.resize((width, round(m.height / SCALE)), Image.BOX)
    im = Image.new("RGBA", (w, h))
    at = ((w - m.width) // 2, (h - m.height) // 2)
    im.paste(SHADE, at, m.point(lambda a: 255 if CUT // 2 <= a < CUT else 0))
    im.paste(RED, at, m.point(lambda a: 255 if a >= CUT else 0))
    (OUT / "motto").mkdir(parents=True, exist_ok=True)
    im.save(OUT / "motto" / png(name))


if __name__ == "__main__":
    for number, text in CARDS.items():
        card(number, text)
