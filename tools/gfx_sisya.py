"""Redraws the trailer captions and logo of the haunted-mansion game (group sisya) into gfx/out/sisya/.

    python -X utf8 tools/gfx_sisya.py
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from gfx import OUT, ROOT, original, png

BRUSH, ROUGH, THIN = "KaushanScript-Regular", "PermanentMarker-Regular", "LiberationSansNarrow-Bold"
PALE, GREEN, WHITE, RED = (222, 231, 255), (189, 255, 198), (255, 255, 255), (255, 0, 0)
SHADOW = (8, 0, 0)


def path_of(pack, name):
    return f"DATA.GRP/SISYA{pack}.PCK/{name}.div"


def save(name, im):
    path = OUT / "sisya" / png(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def line_art(text, font, size, colour, edge, stroke):
    f = ImageFont.truetype(str(ROOT / f"fonts/{font}.ttf"), size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 4, b - t + 4))
    ImageDraw.Draw(im).text((2 - l, 2 - t), text, font=f, fill=colour, stroke_width=stroke, stroke_fill=edge)
    im.putalpha(im.getchannel("A").point(lambda a: 255 if a >= 110 else 0))
    return im.crop(im.getbbox())


def fit(text, font, w, h, colour, edge=None, stroke=0, size=90):
    """One line as large as the box takes; condensed down to 70% before it gets smaller."""
    while size >= 10:
        art = line_art(text, font, size, colour, edge or colour, stroke)
        if art.height <= h and art.width * 0.7 <= w:
            if art.width > w:
                art = art.resize((w, art.height), Image.NEAREST if size < 16 else Image.LANCZOS)
                art.putalpha(art.getchannel("A").point(lambda a: 255 if a >= 110 else 0))
            return art, size
        size -= 1
    raise ValueError(f"{text!r} does not fit {w}x{h}")


def caption(pack, name, lines, font, colour, edge=None, stroke=0):
    """Lines centred in equal bands of the whole picture, all at the smallest size any of them needs."""
    member = path_of(pack, name)
    im = Image.new("RGBA", original(member).size)
    band = im.height // len(lines)
    room = (im.width, band - (1 if band > 14 else 0))
    size = min(fit(s, font, *room, colour, edge, stroke)[1] for s in lines)
    for i, text in enumerate(lines):
        art, _ = fit(text, font, *room, colour, edge, stroke, size)
        im.alpha_composite(art, ((im.width - art.width) // 2, band * i + (band - art.height) // 2))
    save(member, im)


def placed(pack, name, parts):
    """parts = [(text, font, box, colour, edge, stroke)], each centred in its own box."""
    member = path_of(pack, name)
    im = Image.new("RGBA", original(member).size)
    for text, font, (x, y, w, h), colour, edge, stroke in parts:
        art, _ = fit(text, font, w, h, colour, edge, stroke)
        im.alpha_composite(art, (x + (w - art.width) // 2, y + (h - art.height) // 2))
    save(member, im)


def captions():
    caption("00", "Ymoji00", ["\u201cLost Woods\u201d"], BRUSH, WHITE, SHADOW, 1)
    caption("00", "Ymoji01", ["Or else\u2026"], BRUSH, WHITE, (74, 74, 74), 1)
    caption("01", "Ymoji02", ["The", "presence", "of", "spirits"], BRUSH, PALE, (57, 57, 66), 1)
    caption("01", "Ymoji03", ["Old Man"], BRUSH, GREEN)
    caption("01", "Ymoji04", ["Terror"], BRUSH, GREEN)
    placed("01", "Ymoji05", [("Welcome,", BRUSH, (0, 8, 122, 30), WHITE, None, 0),
                             ("dear guest", BRUSH, (126, 0, 154, 47), WHITE, None, 0)])
    caption("01", "Ymoji06", ["Agony"], BRUSH, (74, 123, 74))
    caption("01", "Ymoji07", ["Lost Woods"], BRUSH, (74, 123, 74), (8, 16, 8))
    caption("01", "Ymoji08", ["Man-Eating Mansion"], BRUSH, RED, SHADOW, 1)
    caption("01", "Ymoji09", ["Scream"], BRUSH, GREEN)
    caption("01", "Ymoji10", ["Corpse"], BRUSH, PALE, (41, 41, 49), 2)
    caption("01", "Ymoji11", ["Kill that old man\u2026"], BRUSH, (165, 206, 156))
    caption("01", "Ymoji13", ["Like a mummy"], BRUSH, PALE)
    caption("01", "Ymoji14", ["You", "have", "no need", "to know", "who", "I am"], BRUSH, RED)
    caption("01", "Ymoji15", ["Because this is", "where you die"], BRUSH, (255, 255, 222))
    caption("01", "Ymoji16", ["A girl's", "lips"], BRUSH, PALE)
    caption("01", "Ymoji17", ["You're very perceptive"], BRUSH, WHITE)
    caption("01", "Ymoji18", ["Are you still conscious?"], BRUSH, (198, 198, 198))
    caption("01", "Ymoji19", ["A TeRRiFYiNG", "WoMaN"], ROUGH, RED)
    caption("01", "Ymoji20", list("Midori"), BRUSH, (0, 255, 0), stroke=1)
    caption("02", "Ymoji21", ["Life"], THIN, WHITE, (24, 24, 24), 1)
    caption("02", "Ymoji22", ["Death"], THIN, WHITE, (24, 24, 24), 1)
    caption("02", "Ymoji23", ["Coming January 20, 2000"], BRUSH, WHITE, (66, 66, 66), 1)
    caption("02", "Ymoji24", ["Planned price 1,980 yen"], BRUSH, WHITE, (16, 16, 16), 1)
    with Image.open(OUT / "sisya" / png(path_of("02", "Ymoji24"))) as price:
        for copy in ("DATA.GRP/RUB02.PCK/Ymoji24.div", "GRAPH.GRP/YMOJI24.DIV"):  # the Rubbish Blazon trailer's
            save(copy, price)


def logo():
    """The house behind the title is rebuilt from what shows of it, then the English title goes over it."""
    member = path_of("02", "sishalg")
    a = np.array(original(member).convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    grey = (abs(r - g) < 12) & (abs(g - b) < 12)
    outline = Image.new("L", (a.shape[1], a.shape[0]))
    ImageDraw.Draw(outline).polygon(
        [(122, 40), (140, 30), (152, 30), (163, 19), (171, 26), (176, 22), (180, 15), (185, 22), (190, 19),
         (194, 19), (194, 23), (204, 25), (204, 66), (194, 82), (132, 82), (122, 66)], fill=255)
    house = np.array(outline) > 0
    out = np.full(a.shape, 255)
    shown = house & grey & (r < 250)
    for y in range(a.shape[0]):
        if not house[y].any():
            continue
        # dark walls, fading into the white ground below, as the parts that show do
        level = int(np.interp(y, [15, 54, 68, 82], [33, 41, 150, 255]))
        out[y, house[y]] = level
    for x in range(132, 198, 11):  # tall windows, as the original draws them
        for y in range(34, 58):
            if house[y, x]:
                out[y, x:x + 2] = 74
    out[shown & (np.arange(a.shape[0])[:, None] < 50) & (np.arange(a.shape[1])[None, :] > 164)] = \
        a[shown & (np.arange(a.shape[0])[:, None] < 50) & (np.arange(a.shape[1])[None, :] > 164)]
    im = Image.fromarray(out.astype(np.uint8)).convert("RGBA")
    for text, (x, y, w, h) in [("The Mansion Where", (44, 12, 232, 42)), ("the Dead Call", (72, 56, 200, 46))]:
        face, size = fit(text, ROUGH, w, h, (222, 0, 41), (115, 0, 16), 2)
        shade = Image.new("RGBA", face.size, (16, 16, 16, 255))
        shade.putalpha(face.getchannel("A"))
        at = (x + (w - face.width) // 2, y + (h - face.height) // 2)
        im.alpha_composite(shade, (at[0] + 3, at[1] + 3))
        im.alpha_composite(face, at)
    save(member, im)


captions()
logo()
