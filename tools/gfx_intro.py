"""Redraws the attract-demo slides (group intro) into gfx/out/intro/.

    python -X utf8 tools/gfx_intro.py
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from gfx import OUT, ROOT, original, png

SERIF, SANS = "LiberationSerif-Bold", "LiberationSans-Bold"
WHITE, RED, BLACK = (255, 255, 255), (232, 0, 0), (0, 0, 0)


def font(name, size):
    return ImageFont.truetype(str(ROOT / f"fonts/{name}.ttf"), size)


def shade(size, stops):
    """Vertical gradient through the given colours."""
    w, h = size
    im = Image.new("RGB", size)
    pen = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1) * (len(stops) - 1)
        i = min(int(t), len(stops) - 2)
        k = t - i
        pen.line((0, y, w, y), tuple(round(a + (b - a) * k) for a, b in zip(stops[i], stops[i + 1])))
    return im


def text(parts, name, size, fill=None, edge=None, stroke=0, slant=0.0):
    """One line as RGBA. parts is a string or [(string, colour)]; fill is a colour or a gradient list."""
    if isinstance(parts, str):
        parts = [(parts, None)]
    f = font(name, size)
    asc, desc = f.getmetrics()
    w = int(sum(f.getlength(s) for s, _ in parts)) + 2 * stroke + 2
    h = asc + desc + 2 * stroke
    body = Image.new("RGBA", (w, h))
    x = stroke + 1
    for s, colour in parts:
        mask = Image.new("L", (w, h))
        ImageDraw.Draw(mask).text((x, stroke), s, font=f, fill=255)
        c = colour or fill
        if isinstance(c, list):
            box = mask.getbbox() or (0, 0, w, h)
            paint = Image.new("RGB", (w, h))
            paint.paste(shade((w, box[3] - box[1]), c), (0, box[1]))
        else:
            paint = Image.new("RGB", (w, h), c)
        layer = paint.convert("RGBA")
        layer.putalpha(mask)
        body.alpha_composite(layer)
        x += f.getlength(s)
    if stroke:
        under = Image.new("RGBA", (w, h))
        pen, x = ImageDraw.Draw(under), stroke + 1
        for s, _ in parts:
            pen.text((x, stroke), s, font=f, fill=edge, stroke_width=stroke, stroke_fill=edge)
            x += f.getlength(s)
        under.alpha_composite(body)
        body = under
    if slant:
        extra = int(h * slant) + 1
        body = body.transform((w + extra, h), Image.AFFINE, (1, slant, -extra, 0, 1, 0), Image.BICUBIC)
    return body


def block(im, lines, box, name, size, align="center", pitch=None, **style):
    """Lines in equal steps inside box, all at one size; a line wider than the box is condensed."""
    x, y, w, h = box
    pitch = pitch or h / len(lines)
    drawn = [text(line, name, size, **style) for line in lines]
    for i, art in enumerate(drawn):
        art = art.crop((art.getbbox()[0], 0, art.getbbox()[2], art.height))
        if art.width > w:
            if w / art.width < 0.62:
                raise ValueError(f"{lines[i]!r}: too long for {w}px ({art.width})")
            art = art.resize((w, art.height), Image.LANCZOS)
        dx = {"left": 0, "right": w - art.width}.get(align, (w - art.width) // 2)
        top = round(y + pitch * i + (pitch - art.height) / 2)
        im.alpha_composite(art, (x + dx, max(0, top)))


def save(name, im):
    path = OUT / "intro" / png(f"DKGD.BIN/{name}.TIM")
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def load(name):
    return original(f"DKGD.BIN/{name}.TIM")


def blank(name):
    """The original's size, filled with its background (corner) colour."""
    im = load(name)
    return Image.new("RGBA", im.size, im.getpixel((0, 0)))


def hard(im):
    """One transparent colour on this hardware: no soft edges over it."""
    im.putalpha(im.getchannel("A").point(lambda a: 255 if a >= 110 else 0))
    return im


def transparent_slides():
    im = blank("YFONT")
    block(im, ["The sensation that shook all America,", "\u201cDKG,\u201d lands in Japan at last!"],
          (6, 92, 308, 56), SERIF, 21, fill=WHITE)
    save("YFONT", hard(im))

    im = blank("Y001")
    block(im, ["Takeo Iijima, a top game scenario writer, spent three years after \u201cBurai\u201d and "
               "\u201cFujimaru Jigokuhen\u201d on his finest work. Now it is complete!",
               "A fantasy saga like no other, with a massive script of over 600,000 Japanese characters. "
               "Its name is\u2014"],
          (4, 2, 1016, 76), SERIF, 23, align="left", fill=WHITE)
    save("Y001", hard(im))

    im = blank("Y003")
    block(im, ["The mightiest unit of mighty Kaglantes"], (8, 42, 304, 22), SERIF, 17, fill=WHITE)
    block(im, ["\u201cThe Dragon Knights\u201d"], (8, 83, 304, 30), SERIF, 26, fill=RED)
    block(im, ["Keepers of peace, helpers of the weak,", "scourge of the strong: the people",
               "looked up to them as hope itself."], (8, 137, 304, 57), SERIF, 17, fill=WHITE)
    save("Y003", hard(im))

    im = blank("S009")
    block(im, ["Dad, I want to be a Dragon Knight.", "And I'll become a real man!"], (4, 6, 312, 68), SERIF, 24,
          fill=[(165, 140, 240), (99, 40, 170)], edge=(0, 0, 8), stroke=1)
    save("S009", hard(im))

    im = blank("F002")
    f002 = load("F002").getbbox()
    block(im, [[("Out ", WHITE), ("November 18", RED), ("!!", WHITE)]], (8, f002[1], 304, f002[3] - f002[1]),
          SERIF, 40)
    save("F002", hard(im))


def flat_slides():
    im = blank("S010")
    block(im, ["Aiming to join the Dragon Knights,", "boys come flocking to", "the capital of Kaglantes."],
          (8, 3, 304, 84), SANS, 21, fill=WHITE, slant=0.2)
    save("S010", im)

    im = blank("S106")
    block(im, ["Now boys take on", "the Dragon Knights,", "a narrow gate where",
               "only 0.3 percent pass!!"], (4, 1, 268, 108), SANS, 23, align="left", fill=WHITE, slant=0.2)
    save("S106", im)

    im = blank("S107")
    block(im, ["I'm Prill. You can meet me."], (20, 86, 280, 24), SERIF, 20, fill=BLACK, slant=0.15)
    block(im, [[("If you're a ", BLACK), ("REAL", RED), (" man\u2026", BLACK)]], (20, 111, 280, 24), SERIF, 20,
          slant=0.15)
    block(im, ["you'll meet me for sure."], (20, 136, 280, 24), SERIF, 20, fill=BLACK, slant=0.15)
    save("S107", im)

    im = blank("S108")
    block(im, ["Boys with dreams will change the future.", "And on learning the secret of",
               "the Dragon Knights' birth,", "a boy will discover his true self."], (4, 3, 312, 100), SERIF, 20,
          fill=[(255, 255, 255), (132, 173, 148)], edge=(0, 74, 33), stroke=1)
    save("S108", im)

    im = blank("S109")
    block(im, ["Young man, take heart and set forth!"], (4, 0, 312, 24), SERIF, 20, fill=(247, 0, 0), slant=0.2)
    save("S109", im)

    im = blank("F000")
    block(im, ["Pandora Box pours", "everything it has into", "this fantasy saga"], (10, 48, 300, 132), SERIF, 34,
          fill=WHITE, slant=0.15)
    save("F000", im)

    im = blank("F001")
    block(im, ["Our First Release"], (10, 66, 300, 50), SERIF, 40, fill=WHITE)
    block(im, ["Makes Its Entrance!"], (10, 126, 300, 56), SERIF, 40, fill=WHITE)
    save("F001", im)

    im = blank("F004")
    block(im, ["On sale November 18, 1999", "List price 1,980 yen"], (8, 24, 304, 80), SERIF, 28, fill=WHITE)
    block(im, ["Produced and copyrighted by", "Pandora Box Co., Ltd."], (8, 124, 304, 86), SERIF, 25, fill=WHITE)
    save("F004", im)


def colour_mask(a, kind):
    r, g, b = (a[..., i].astype(int) for i in range(3))
    if kind == "chico":
        return ((r > 110) & (g < 45) & (b < 50)) | ((r > 190) & (g > 130) & (b < 40))
    if kind == "pat":
        return ((r > 180) & (g < 90) & (b < 70)) | ((b > 110) & (r < 60) & (g < 110)) \
            | ((r > 180) & (g > 180) & (b > 225))
    if kind == "bobo":
        return (g > r + 12) & (g >= b - 8) & (g > 30)
    if kind == "lilith":
        return ((r > 170) & (g < 60) & (b < 70)) | ((r > 220) & (g > 170) & (b < 150)) \
            | ((r > 235) & (g > 215))
    if kind == "billy":
        return (abs(r - g) < 14) & (abs(g - b) < 14) & (r > 45)
    return ((r > 190) & (g > 80) & (g < 180) & (b < 50)) | ((b > 160) & (r < 140))


# card: caption box, caption lines, name, name kind, name box, boundary of the art under the name (side, x), colours
CARDS = {
    "S099": ((10, 12, 170, 96), ["A slum hooligan", "out to sneak into", "the Dragon Knights", "to dodge prison"],
             "Chico Navant", "chico", (12, 192, 190, 34), ("left", 146), [(150, 0, 0), (232, 30, 0)], (255, 200, 0)),
    "S100": ((152, 18, 164, 72), ["A beautiful boy", "shrouded entirely", "in mystery"],
             "Pat Duquesne", "pat", (110, 194, 206, 33), ("right", 190), [(255, 255, 255), (0, 50, 170)],
             (230, 40, 0)),
    "S101": ((8, 14, 164, 126), ["He couldn't let go", "of an old dream, so", "he quit fishing to",
                                 "brave the grueling", "Dragon Knights trials:", "man of the sea, 36"],
             "Bobo Gentatsu", "bobo", (14, 198, 202, 30), ("left", 118), [(40, 200, 100), (0, 120, 70)], None),
    "S102": ((164, 10, 152, 134), ["The youngest ever", "to win the fighting", "tournament now",
                                   "challenges the rules", "of Dragon Knights:", "world's strongest girl"],
             "Lilith Lambardi", "lilith", (116, 192, 200, 38), ("right", 178), [(255, 240, 190), (232, 30, 0)],
             (170, 0, 0)),
    "S103": ((8, 12, 172, 130), ["A thoroughbred of", "the noble House of", "Schwantz, whose",
                                 "big brother Michael", "is the ace of the", "Sky Dragon Corps"],
             "Billy Schwantz", "billy", (12, 186, 188, 36), ("left", 176), [(255, 255, 255), (90, 90, 90)], None),
    "S104": ((10, 20, 176, 80), ["A boy setting out", "from the frontier village", "of Boheim",
                                 "with a dream"],
             "Daik Thompson", "daik", (12, 189, 186, 33), ("left", 183), [(150, 220, 255), (0, 90, 220)],
             (240, 130, 0)),
}


def flat_fill(a, hole):
    """Cel art: grow the commonest neighbouring colour into the hole, so no new shades or blur appear."""
    a, hole = a.copy(), hole.copy()
    while hole.any():
        done = []
        for y, x in zip(*np.nonzero(hole)):
            y0, x0 = max(0, y - 2), max(0, x - 2)
            known = a[y0:y + 3, x0:x + 3][~hole[y0:y + 3, x0:x + 3]]
            if len(known) >= 5:
                colours, count = np.unique(known, axis=0, return_counts=True)
                done.append((y, x, colours[count.argmax()]))
        if not done:
            raise ValueError("hole with no neighbours")
        for y, x, colour in done:
            a[y, x], hole[y, x] = colour, False
    return a


TOUCHING = {"S099": [(180, 14, 50, 24)], "S102": [(164, 116, 26, 18)], "S103": [(146, 78, 44, 30)]}


def character_cards():
    for card, (box, lines, name, kind, nbox, (side, edge_x), fill, rim) in CARDS.items():
        im = load(card)
        a = np.array(im.convert("RGB"))
        r, g, b = (a[..., i].astype(int) for i in range(3))
        # captions: lit blobs with hardly any colour are letters; the character is a coloured one
        lit = (a.max(axis=2) > 0).astype(np.uint8)
        coloured = (a.max(axis=2).astype(int) - a.min(axis=2)) >= 20
        count, labels = cv2.connectedComponents(lit, connectivity=8)
        total = np.bincount(labels.ravel(), minlength=count)
        tinted = np.bincount(labels.ravel(), weights=coloured.ravel(), minlength=count)
        letter_blob = tinted < 0.08 * total
        letter_blob[0] = False
        top = np.zeros(lit.shape, bool)
        top[:175] = True
        a[letter_blob[labels] & top] = 0
        for rx, ry, rw, rh in TOUCHING.get(card, []):  # letters that touch the art: take out the colourless pixels
            part = a[ry:ry + rh, rx:rx + rw]
            part[part.max(axis=2).astype(int) - part.min(axis=2) < 40] = 0
        # name: black where only black lay under it, repainted art where it crossed the character
        x, y, w, h = nbox
        y, h, x, w = y - 6, h + 8, max(0, x - 4), w + 8
        region = np.zeros(lit.shape, bool)
        region[y:y + h, x:x + w] = True
        columns = np.arange(320)[None, :]
        over_art = region & ((columns >= edge_x) if side == "left" else (columns <= edge_x))
        a[region & ~over_art] = 0
        letters = (colour_mask(a, kind) & over_art).astype(np.uint8)
        grow = 3 if kind in ("chico", "daik", "billy") else 5  # the others have wider soft edges
        letters = cv2.dilate(letters, np.ones((grow, grow), np.uint8)) & over_art.astype(np.uint8)
        a = flat_fill(a, letters.astype(bool))
        # stray soft edges of the old letters left on the black
        left = (a.max(axis=2) > 0).astype(np.uint8)
        count, labels, stats, _ = cv2.connectedComponentsWithStats(left, connectivity=8)
        small = stats[:, cv2.CC_STAT_AREA] < 60
        small[0] = False
        a[small[labels] & region] = 0
        im = Image.fromarray(a).convert("RGBA")
        block(im, lines, box, SANS, 18, align="left", fill=WHITE, edge=BLACK, stroke=1, slant=0.2)
        x, y, w, h = nbox  # as given in CARDS, without the clearing margin
        block(im, [name], (x + 2, y, w - 4, h), SERIF, 30, align="right" if side == "right" else "left", fill=fill,
              edge=rim or (0, 20, 10), stroke=1, slant=0.3)
        save(card, im)


def battle():
    im = load("D011")
    a = np.array(im.convert("RGB"))
    boxes = [("Daik", (15, 184, 46, 17)), ("Chico", (167, 184, 46, 17)),
             ("Pat", (15, 206, 46, 17)), ("Bobo", (167, 206, 50, 17))]
    mask = np.zeros(a.shape[:2], np.uint8)
    for _, (x, y, w, h) in boxes:
        part = a[y:y + h, x:x + w].astype(int)
        white = (part.min(axis=2) > 150).astype(np.uint8)
        near = cv2.dilate(white, np.ones((3, 3), np.uint8))
        dark = (part.max(axis=2) < 40).astype(np.uint8)
        mask[y:y + h, x:x + w] = white | (near & dark) | cv2.dilate(white, np.ones((2, 2), np.uint8))
    a = cv2.inpaint(a, mask, 3, cv2.INPAINT_TELEA)
    im = Image.fromarray(a).convert("RGBA")
    for name, (x, y, w, h) in boxes:
        art = text(name, SANS, 13, fill=WHITE, edge=BLACK, stroke=1)
        art = art.crop(art.getbbox())
        im.alpha_composite(art, (x + 2, y + (h - art.height) // 2))
    save("D011", im)


transparent_slides()
flat_slides()
character_cards()
battle()
