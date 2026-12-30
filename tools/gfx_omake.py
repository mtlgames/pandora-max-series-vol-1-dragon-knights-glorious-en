"""English pictures for the omake group (bonus menu icons, trailer posters and thumbnails, the cinema lobby).

    python -X utf8 tools/gfx_omake.py     rebuild every picture into gfx/out/omake/
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from gfx import ROOT, original
from gfx_ui import NARROW, SANS, SERIF, boxes, grow, inpaint, lum, mask, put, save

BRUSH, ROUND, MARKER, TALL = "KaushanScript-Regular", "LilitaOne-Regular", "PermanentMarker-Regular", "Anton-Regular"
SS = 4  # supersampling for lettering that is turned or outlined


def out(name, im):
    save(name, im, "omake")


def stamp(im, layer, centre, angle=0):
    """Lay an RGBA layer drawn at SS times the size onto im, turned by `angle`, centred on `centre`."""
    if angle:
        layer = layer.rotate(angle, Image.BICUBIC, expand=True)
    layer = layer.resize((round(layer.width / SS), round(layer.height / SS)), Image.LANCZOS)
    full = Image.new("RGBA", im.size)
    full.paste(layer, (round(centre[0] - layer.width / 2), round(centre[1] - layer.height / 2)))
    im.alpha_composite(full)


def word(text, font, width, height, fill, rings=(), shadow=None):
    """Lettering filling width x height screen pixels, drawn SS times larger.

    rings: (colour, screen pixels) outlines from the inside out; shadow: (colour, offset in screen pixels).
    """
    f = ImageFont.truetype(str(ROOT / f"fonts/{font}.ttf"), 40 * SS)
    l, t, r, b = f.getbbox(text)
    m = Image.new("L", (r - l, b - t))
    ImageDraw.Draw(m).text((-l, -t), text, font=f, fill=255)
    m = m.resize((width * SS, height * SS), Image.LANCZOS)
    pad = SS * (int(sum(px for _, px in rings)) + (shadow[1] if shadow else 0) + 1)
    base = Image.new("L", (m.width + 2 * pad, m.height + 2 * pad))
    base.paste(m, (pad, pad))
    layer = Image.new("RGBA", base.size)

    def grown(px):
        n = 2 * int(round(px * SS)) + 1
        return Image.fromarray(cv2.dilate(np.array(base), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))))

    total = sum(px for _, px in rings)
    if shadow:
        moved = Image.new("L", base.size)
        moved.paste(grown(total), (shadow[1] * SS, shadow[1] * SS))
        layer.paste(shadow[0], (0, 0), moved)
    for colour, px in reversed(rings):
        layer.paste(colour, (0, 0), grown(total))
        total -= px
    layer.paste(fill, (0, 0), base)
    return layer


def hard_edges(im):
    im.putalpha(im.getchannel("A").point(lambda a: 255 if a >= 128 else 0))
    return im


# ---- menu icons ---------------------------------------------------------------

def side_story():
    a = np.array(original("DKGT.BIN/OMAKEICO.FUS#0"))
    letters = (lum(a) > 150) & boxes(a.shape[:2], [(44, 61, 86, 77), (18, 82, 111, 107)])
    ink = grow(letters, 5) & boxes(a.shape[:2], [(17, 59, 111, 109)])
    im = inpaint(Image.fromarray(a), ink, 4)
    dark, white = (8, 16, 40, 255), (248, 248, 248, 255)
    for text, w, h, y in (("Side Story", 60, 11, 68), ("Billy's Youth", 88, 13, 93)):
        stamp(im, word(text, SANS, w, h, white, [(dark, 1.3)]), (64, y))
    for name in ("DKGT.BIN/OMAKEICO.FUS#0", "DKGT.BIN/AP06.TIM"):
        out(name, im)


def flower(d, x, y, colour):
    for k in range(5):
        t = np.radians(72 * k - 90)
        cx, cy = x + 4.6 * np.cos(t), y + 4.2 * np.sin(t)
        d.ellipse(((cx - 4) * SS, (cy - 3.8) * SS, (cx + 4) * SS, (cy + 3.8) * SS), fill=colour)
    d.ellipse(((x - 3.2) * SS, (y - 3.2) * SS, (x + 3.2) * SS, (y + 3.2) * SS), fill=(222, 222, 0, 255))


def gocha():
    src = original("DKGT.BIN/OMAKEICO.FUS#1")
    garden = Image.new("RGBA", (128 * SS, 128 * SS))
    d = ImageDraw.Draw(garden)
    red, pink, navy, green = (222, 49, 0, 255), (189, 0, 165, 255), (33, 0, 123, 255), (0, 123, 16, 255)
    for x, y, colour in ((116, 66, navy), (11, 70, red), (25, 74, pink), (53, 74, navy), (77, 71, pink),
                         (38, 78, red), (65, 78, green), (91, 76, red), (108, 77, pink)):
        flower(d, x, y, colour)
    im = garden.resize((128, 128), Image.LANCZOS)
    logo = word("Gocha Chill", ROUND, 106, 27, (255, 123, 0, 255),
                [((214, 49, 0, 255), 1), ((255, 247, 230, 255), 1.6), ((255, 165, 173, 255), 1)])
    stamp(im, logo, (64, 57), 4)
    face = src.crop((55, 45, 67, 52))  # the little head that sits on the logo
    oval = Image.new("L", face.size)
    ImageDraw.Draw(oval).ellipse((1, 0, 10, 6), fill=255)
    im.paste(face, (62, 37), oval)
    title = word("Chill-chan Trims the Tree", NARROW, 112, 9, (248, 248, 255, 255), [((24, 49, 173, 255), 1.3)])
    stamp(im, title, (64, 93))
    hard_edges(im)
    for name in ("DKGT.BIN/OMAKEICO.FUS#1", "DKGT.BIN/AP07.TIM"):
        out(name, im)


def coming_soon():
    src = np.array(original("DKGT.BIN/OMAKEICO.FUS#2"))
    a = src.copy()
    left, right = (10, 31), (101, 118)
    # sprocket strips repeat down the film: rebuild each from its rows that no brush stroke crosses
    for x0, x1, clean in ((*left, (80, 128)), (*right, (0, 56))):
        strip = src[:, x0:x1, :3].astype(int)
        block = strip[clean[0]:clean[1]]
        period = min(range(7, 16), key=lambda p: np.abs(block[p:] - block[:-p]).mean())
        for y in range(128):
            from_y = clean[0] + (y - clean[0]) % period
            a[y, x0:x1, :3] = src[from_y, x0:x1, :3]
    inner = boxes(a.shape[:2], [(31, 0, 101, 128)])
    ink = grow((lum(src) > 135) & inner, 7) & inner
    im = Image.fromarray(a)
    im = inpaint(im, ink, 6)
    white, edge = (248, 248, 248, 255), (16, 16, 16, 255)
    for text, w, h, centre in (("Coming", 86, 34, (60, 36)), ("Soon", 72, 37, (68, 89))):
        stamp(im, word(text, BRUSH, w, h, white, [(white, 0.7), (edge, 1)]), centre, 9)
    alpha = Image.fromarray(src[..., 3])
    im.putalpha(alpha)
    for name in ("DKGT.BIN/OMAKEICO.FUS#2", "DKGT.BIN/AP08.TIM"):
        out(name, im)


def completion():
    a = np.array(original("DKGT.BIN/OMAKEICO.FUS#5"))
    top, bottom = 54, 91
    above, below = np.where(a[top - 1, :, 3] > 0)[0], np.where(a[bottom, :, 3] > 0)[0]
    for y in range(top, bottom):
        t = (y - top + 1) / (bottom - top + 1)
        xs = np.arange(round(above.min() + (below.min() - above.min()) * t),
                       round(above.max() + (below.max() - above.max()) * t) + 1)
        upper = a[top - 1, np.clip(xs, above.min() + 2, above.max() - 2), :3].astype(float)
        lower = a[bottom, np.clip(xs, below.min() + 2, below.max() - 2), :3].astype(float)
        a[y] = 0
        dither = np.array(((-9, 3), (9, -3)))[y % 2, xs % 2][:, None]  # hides the palette's gaps in the blend
        blend = upper + (lower - upper) * t
        glow = np.exp(-(((xs - 62) / 20.0) ** 2 + ((y - 82) / 18.0) ** 2))[:, None]  # the pale heart of the triangle
        a[y, xs, :3] = np.clip(blend + (np.array((250, 244, 236)) - blend) * glow * 0.8 + dither, 0, 255)
        a[y, xs, 3] = 255
    im = Image.fromarray(a)
    stamp(im, word("Completion", SANS, 104, 19, (16, 16, 16, 255), [((255, 255, 255, 255), 2)]), (64, 70))
    out("DKGT.BIN/OMAKEICO.FUS#5", hard_edges(im))


# ---- the four posters ---------------------------------------------------------

def poster():
    a = np.array(original("DKGT.BIN/POSTER.TIM"))

    # top left: grey striped band, rising to the right
    band = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(band, [np.array([(16, 58), (138, 13), (142, 62), (21, 108)])], 1)
    inner = cv2.erode(band, np.ones((5, 5), np.uint8)) > 0
    value = lum(a)
    ink = grow(((value > 232) | (value < 100)) & inner, 5) & inner
    filled = a.copy()
    for x in range(0, 160):
        rows = np.where(band[:120, x] > 0)[0]
        free = rows[~ink[rows, x] & (value[rows, x] >= 110) & (value[rows, x] <= 228)]
        for y in rows[ink[rows, x]]:
            if len(free):
                filled[y, x] = a[free[np.argmin(np.abs(free - y))], x]
    im = Image.fromarray(filled)
    black, white = (8, 8, 8, 255), (255, 255, 255, 255)
    stamp(im, word("Layoff Morning", SANS, 114, 22, white, [(black, 1.6)]), (79, 61), 20.3)

    # top right: dim upright letters on black
    im.paste((0, 0, 0, 255), (160, 0, 320, 120))
    for text, w, y in (("CHRYSALIS", 96, 36), ("OF DARKNESS", 110, 82)):
        layer = word(text, TALL, w, 38, (66, 66, 66, 255))
        px = np.array(layer)
        for x in range(0, px.shape[1], 3 * SS):  # the upright scoring of the original
            px[:, x:x + SS, :3] = px[:, x:x + SS, :3] // 3
        stamp(im, Image.fromarray(px), (240, y))
    stamp(im, word("YAMI NO SANAGI", SANS, 66, 7, (165, 40, 16, 255)), (240, 60))

    # bottom left: the logo stays, the blue subtitle is redrawn on its arc
    region = np.array(im)
    blue = (region[..., 2].astype(int) - region[..., 0] > 40) & boxes(region.shape[:2], [(0, 186, 160, 240)])
    region[grow(blue, 3) & boxes(region.shape[:2], [(0, 188, 160, 240)])] = (0, 0, 0, 255)
    im = Image.fromarray(region)
    arc(im, "~Kimochi Sensation~", ROUND, 15, [(16, 229), (78, 205), (146, 209)], (0, 173, 239, 255))

    # bottom right: house silhouette behind jagged red letters
    im.paste((255, 255, 255, 255), (160, 120, 320, 240))
    house = Image.new("L", (160, 120))
    d = ImageDraw.Draw(house)
    d.polygon([(30, 46), (56, 22), (68, 33), (68, 20), (73, 8), (78, 20), (80, 26), (82, 20), (87, 8), (92, 20),
               (92, 33), (104, 22), (130, 46), (120, 46), (120, 104), (40, 104), (40, 46)], fill=255)
    for x in (48, 66, 88, 106):  # windows
        for y in (54, 76):
            d.rectangle((x, y, x + 7, y + 12), fill=0)
    fade = np.clip(np.linspace(-0.35, 1.25, 120), 0, 1)[:, None]
    shade = np.repeat((24 + fade * 231), 160, axis=1).astype(np.uint8)
    im.paste(Image.fromarray(shade).convert("RGBA"), (160, 120), house)
    red, deep = (206, 0, 33, 255), (90, 0, 16, 255)
    for text, w, h, x, y in (("The Mansion", 128, 27, 232, 146), ("Where the", 100, 24, 250, 178),
                             ("Dead Call", 122, 30, 242, 213)):
        stamp(im, word(text, MARKER, w, h, red, [(deep, 1)], (black, 3)), (x, y), 4)
    out("DKGT.BIN/POSTER.TIM", im)


def arc(im, text, font, size, points, colour):
    """Letters set one by one along the parabola through three points."""
    xs, ys = zip(*points)
    curve = np.polyfit(xs, ys, 2)
    f = ImageFont.truetype(str(ROOT / f"fonts/{font}.ttf"), size * SS)
    total = f.getlength(text) / SS
    squeeze = min(1.0, (xs[-1] - xs[0]) / total)
    pen = (xs[0] + xs[-1]) / 2 - total * squeeze / 2
    for c in text:
        adv = f.getlength(c) / SS * squeeze
        x = pen + adv / 2
        slope = 2 * curve[0] * x + curve[1]
        tile = Image.new("RGBA", (30 * SS, 30 * SS))
        ImageDraw.Draw(tile).text((15 * SS, 15 * SS), c, font=f, fill=colour, anchor="mm")
        tile = tile.resize((round(tile.width * squeeze), tile.height), Image.LANCZOS)
        stamp(im, tile, (x, np.polyval(curve, x)), -np.degrees(np.arctan(slope)))
        pen += adv


# ---- 60x88 poster thumbnails, in colour and in grey ---------------------------

def small(im, text, font, size, centre, colour, width=54, shadow=None, angle=0):
    """One line for the thumbnails; the 256-colour palettes carry the anti-aliasing."""
    m = mask(text, font, size, width)
    layer = Image.new("RGBA", (m.width + 2, m.height + 2))
    if shadow:
        for dx, dy in ((1, 1), (2, 1), (1, 2)):
            layer.paste(shadow, (dx, dy), m)
    layer.paste(colour, (0, 0), m)
    if angle:
        layer = layer.rotate(angle, Image.BICUBIC, expand=True)
    full = Image.new("RGBA", im.size)
    full.paste(layer, (centre[0] - layer.width // 2, centre[1] - layer.height // 2))
    im.alpha_composite(full)


def thumbnails():
    for number in range(5):
        for grey in (False, True):
            src = f"DKGT.BIN/YOKOKUP.FUS#{number + 5 * grey}"
            names = [src] if grey else [src, f"DKGT.BIN/AP{16 + number}.TIM"]
            im = thumbnail(number, np.array(original(src)), grey)
            for name in names:
                out(name, im)


def thumbnail(number, a, grey):
    def ink(r, g, b):
        v = (r * 299 + g * 587 + b * 114) // 1000
        return (v, v * 97 // 100, v * 90 // 100, 255) if grey else (r, g, b, 255)

    white, black = (255, 255, 255, 255), (8, 8, 8, 255)
    if number == 0:  # the mansion: fog gradient under the title
        start = np.median(a[45, 3:57, :3], axis=0)
        for y in range(46, 86):
            t = min(1.0, (y - 45) / 24)
            a[y, 2:58, :3] = start + (np.array((255, 255, 255)) - start) * t
        im = Image.fromarray(a)
        for text, font, size, y in (("The Mansion", NARROW, 11, 53), ("Where the", NARROW, 11, 65),
                                    ("Dead Call", NARROW, 13, 77)):
            small(im, text, font, size, (29, y), ink(198, 0, 24), 53, ink(24, 0, 0))
    elif number == 1:  # chrysalis: black card
        a[20:82, 2:58] = a[10, 10]
        im = Image.fromarray(a)
        small(im, "Chrysalis", TALL, 14, (30, 36), ink(230, 230, 230), 52)
        small(im, "of Darkness", TALL, 12, (30, 54), ink(198, 198, 198), 52)
        small(im, "Yami no Sanagi", NARROW, 8, (30, 74), ink(181, 41, 16), 52)
    elif number == 2:  # yellow name plate
        for y in range(6, 19):
            a[y, 6:56, :3] = a[y, 5, :3]
        im = Image.fromarray(a)
        small(im, "RUBBISH", NARROW, 9, (30, 8), ink(0, 66, 99), 46)
        small(im, "BLAZON", NARROW, 9, (30, 16), ink(0, 66, 99), 46)
    elif number == 3:  # slanted banner across the sky
        sheet = Image.fromarray(a)
        big = Image.new("L", (60 * SS, 88 * SS))
        ImageDraw.Draw(big).polygon([(2 * SS, 14 * SS), (58 * SS, 9 * SS), (58 * SS, 24 * SS), (2 * SS, 33 * SS)],
                                    fill=255)
        cloth = Image.new("RGBA", (60, 88), ink(156, 156, 156))
        d = ImageDraw.Draw(cloth)
        for x in range(0, 60, 4):
            d.line((x, 0, x, 88), fill=ink(181, 181, 181), width=2)
        sheet.paste(cloth, (0, 0), big.resize((60, 88), Image.LANCZOS).point(lambda v: 255 if v > 127 else 0))
        im = sheet
        small(im, "Layoff Morning", NARROW, 10, (30, 20), white, 53, black, 7)
    else:  # Catch!: only the blue subtitle changes
        colour = np.array(original("DKGT.BIN/YOKOKUP.FUS#4")).astype(int)  # tells the subtitle from the logo
        found = (colour[..., 2] - colour[..., 0] > 40) & boxes(a.shape[:2], [(2, 72, 58, 86)])
        found = grow(found, 3) & boxes(a.shape[:2], [(2, 72, 58, 86)])
        for y in range(72, 86):
            if found[y].any():
                a[y][found[y], :3] = np.median(a[y, 2:58, :3][~found[y, 2:58]], axis=0)
        im = Image.fromarray(a)
        small(im, "~Sensation~", SANS, 9, (30, 79), ink(0, 123, 206), 52, white)
    return im


# ---- cinema lobby -------------------------------------------------------------

def lobby():
    src = original("DKGT.BIN/B165.TIM")
    x0, y0, x1, y1 = 137, 121, 185, 143
    wide = 11  # the sign grows to the right to take the English words
    sign = src.crop((x0, y0, x1, y1))
    a = np.array(sign)
    h, w = a.shape[:2]
    new = np.zeros((h, w + wide, 4), np.uint8)
    new[:, :w - 3] = a[:, :w - 3]
    new[:, -3:] = a[:, -3:]
    for x in range(w - 3, w + wide - 3):
        new[:, x] = a[:, w - 4]
    body = a[2:h - 2, 2:w - 2, :3]
    base = np.median(body[lum(body) < 140], axis=0)
    for y in range(2, h - 2):  # plain plate with the same diagonal sheen behind the words
        for x in range(21, w + wide - 2):
            sheen = 8 if (x + y) % 16 < 7 else -4
            new[y, x, :3] = np.clip(base + sheen, 0, 255)
    board = Image.fromarray(new)
    for text, y in (("Select", 3), ("Watch", 12)):
        m = mask(text, SANS, 10, 33, mono=True)
        put(board, m, (23, y), (239, 239, 239, 255), (8, 8, 8, 255), ((1, 1),))
    im = src.copy()
    im.paste(src.crop((x1, y0, x1 + 3, y1)), (x1 + wide, y0))  # the soft shadow round the sign
    im.paste(board, (x0, y0))
    out("DKGT.BIN/B165.TIM", im)


def main():
    side_story()
    gocha()
    coming_soon()
    completion()
    poster()
    thumbnails()
    lobby()


if __name__ == "__main__":
    main()
