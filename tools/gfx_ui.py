"""English pictures for the ui group (menus, banners, shop windows, action-game instructions).

    python -X utf8 tools/gfx_ui.py        rebuild every picture into gfx/out/ui/
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from gfx import OUT, ROOT, original, png

SANS, NARROW, SERIF = "LiberationSans-Bold", "LiberationSansNarrow-Bold", "LiberationSerif-Bold"


def mask(text, font, size, width=None, mono=False):
    """The letters as a tight L mask, condensed to `width` if wider. mono: no anti-aliasing."""
    f = ImageFont.truetype(str(ROOT / f"fonts/{font}.ttf"), size)
    l, t, r, b = f.getbbox(text)
    m = Image.new("L", (r - l + 4, b - t + 4))
    d = ImageDraw.Draw(m)
    if mono:
        d.fontmode = "1"
    d.text((2 - l, 2 - t), text, font=f, fill=255)
    m = m.crop(m.getbbox())
    if width and m.width > width:
        m = m.resize((width, m.height), Image.LANCZOS)
        if mono:
            m = m.point(lambda v: 255 if v >= 110 else 0)
    return m


def put(im, m, xy, fill, shadow=None, offsets=(), outline=None):
    """Stamp mask m at xy in `fill`, over an optional drop shadow or 1 px outline."""
    x, y = xy
    big = Image.new("L", im.size)
    big.paste(m, (x, y))
    if outline:
        grown = cv2.dilate(np.array(big), np.ones((3, 3), np.uint8))
        im.paste(outline, (0, 0), Image.fromarray(grown))
    for dx, dy in offsets:
        moved = Image.new("L", im.size)
        moved.paste(m, (x + dx, y + dy))
        im.paste(shadow, (0, 0), moved)
    if isinstance(fill, Image.Image):  # gradient the size of m
        im.paste(fill, (x, y), m)
    else:
        im.paste(fill, (0, 0), big)


def save(name, im, group="ui"):
    (OUT / group).mkdir(parents=True, exist_ok=True)
    im.save(OUT / group / png(name))


def inpaint(im, m, radius=3):
    """Repair the pixels under boolean array m from their surroundings; alpha is kept."""
    a = np.array(im)
    a[..., :3] = cv2.inpaint(a[..., :3].copy(), m.astype(np.uint8) * 255, radius, cv2.INPAINT_TELEA)
    return Image.fromarray(a)


def boxes(shape, rects):
    b = np.zeros(shape, bool)
    for x0, y0, x1, y1 in rects:
        b[y0:y1, x0:x1] = True
    return b


def grow(m, n=3):
    return cv2.dilate(m.astype(np.uint8), np.ones((n, n), np.uint8)) > 0


def lum(a):
    return a[..., :3].astype(int) @ np.array([299, 587, 114]) // 1000


# ---- options menu ---------------------------------------------------------

def stacked(name, labels, size):
    """White pixel labels, one per 16 px row, on transparency."""
    w, h = original(name).size
    im = Image.new("RGBA", (w, h))
    for i, text in enumerate(labels):
        m = mask(text, SANS, size, w - 1, mono=True)
        put(im, m, ((w - m.width) // 2, i * 16 + (16 - m.height) // 2), (255, 255, 255, 255))
    save(name, im)


PIXELS = {  # 3x6 and 5x6 pixel capitals for the speaker icons
    "M": ["10001", "11011", "10101", "10101", "10001", "10001"],
    "O": ["010", "101", "101", "101", "101", "010"],
    "N": ["1001", "1101", "1101", "1011", "1011", "1001"],
    "S": ["011", "100", "010", "001", "001", "110"],
    "T": ["111", "010", "010", "010", "010", "010"],
    "E": ["111", "100", "110", "100", "100", "111"],
    "R": ["110", "101", "101", "110", "101", "101"],
}


def pixel_word(word):
    w = sum(len(PIXELS[c][0]) + 1 for c in word) - 1
    m = Image.new("L", (w, 6))
    x = 0
    for c in word:
        for y, row in enumerate(PIXELS[c]):
            for dx, v in enumerate(row):
                if v == "1":
                    m.putpixel((x + dx, y), 255)
        x += len(PIXELS[c][0]) + 1
    return m


def sound_icons():
    name = "DKGT.BIN/AP_1.TIM"
    a = np.array(original(name))
    letters = (a[..., 2] > 200) & (a[..., 3] > 0)  # the two blues are used by the lettering only
    todo = [tuple(p) for p in np.argwhere(letters)]
    a[letters] = 0
    for y, x in todo:  # give back the icon where it ran behind a letter: opposite sides both icon
        for (ay, ax), (by, bx) in (((-1, 0), (1, 0)), ((0, -1), (0, 1)), ((-2, 0), (1, 0)), ((-1, 0), (2, 0))):
            p, q = (y + ay, x + ax), (y + by, x + bx)
            if all(0 <= r < a.shape[0] and 0 <= c < a.shape[1] and a[r, c, 3] for r, c in (p, q)):
                a[y, x] = a[p]
                break
    im = Image.fromarray(a)
    for word, centre in (("MONO", 12), ("STEREO", 35)):
        m = pixel_word(word)
        put(im, m, (centre - m.width // 2, 10), (189, 198, 255, 255), (90, 57, 0, 255), ((1, 1),))
    save(name, im)


# ---- title menu buttons -----------------------------------------------------

def title_buttons():
    name = "DKGT.BIN/AP0234.TIM"
    a = np.array(original(name))
    region = boxes(a.shape[:2], [(13, r + 2, 83, r + 14) for r in (0, 16, 32, 48)])
    ink = grow((lum(a) < 180) & region) & region
    clean = a.copy()
    for y in range(a.shape[0]):
        pool = [x for x in range(12, 84) if not ink[y, x]]
        for n, x in enumerate(np.where(ink[y])[0]):
            near = sorted(pool, key=lambda p: abs(p - x))[:6]
            clean[y, x] = a[y, near[(n * 5 + y) % len(near)]] if near else a[y, 12]
    im = Image.fromarray(clean)
    for i, text in enumerate(("New Game", "Load Game", "Extras", "Options")):
        m = mask(text, SERIF, 13, 70)
        put(im, m, ((96 - m.width) // 2, i * 16 + (16 - m.height + 1) // 2), (66, 41, 24, 255))
    save(name, im)


# ---- credits and warning ----------------------------------------------------

def credits():
    im = Image.new("RGBA", (320, 240), (0, 0, 0, 255))
    for text, size, y in (("Created and Copyrighted by", 15, 99), ("Pandora Box Co., Ltd.", 17, 126)):
        m = mask(text, SANS, size)
        put(im, m, ((320 - m.width) // 2, y), (255, 255, 255, 255))
    save("DKGT.BIN/LAST.TIM", im)


def warning():
    name = "SYSG.GRP/WARNING.TIM"
    im = original(name)
    black = (0, 0, 0, 255)
    im.paste((255, 0, 0, 255), (0, 22, 128, 128))
    for text, size, y in (("IMAGE", 32, 32), ("MISSING", 28, 62)):
        m = mask(text, SERIF, size, 116, mono=True)
        put(im, m, ((128 - m.width) // 2, y), black)
    for text, x, y in (("Cause:", 10, 89), ("\u2022 No image data.", 14, 101), ("\u2022 No free memory.", 14, 113)):
        put(im, mask(text, SERIF, 12, 110, mono=True), (x, y), black)
    save(name, im)


# ---- world map banners ------------------------------------------------------

def banner(name, text, size, track=0.6):
    """Carved lettering along the arch of the stone ribbon."""
    a = np.array(original(name))
    region = boxes(a.shape[:2], [(21, 4, 147, 26)])
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    centre = 11 + 5.0 * ((xx - 84) / 56.0) ** 2
    region &= abs(yy - centre) <= 8.5
    letters = (lum(a) > 112) & region & (a[..., 3] > 0)
    ink = grow(letters, 3)
    ink |= np.roll(np.roll(ink, 1, 0), 1, 1)
    im = inpaint(Image.fromarray(a), ink & (a[..., 3] > 0))

    f = ImageFont.truetype(str(ROOT / f"fonts/{SERIF}.ttf"), size)
    total = f.getlength(text) + (len(text) - 1) * track
    squeeze = min(1.0, 116 / total)
    layer_shadow, layer = Image.new("L", a.shape[1::-1]), Image.new("L", a.shape[1::-1])
    pen = 84 - total * squeeze / 2
    ascent = f.getbbox("H")
    mid = (ascent[1] + ascent[3]) / 2
    for c in text:
        adv = f.getlength(c)
        cx = pen + adv * squeeze / 2
        cy = 11.5 + 5.0 * ((cx - 84) / 56.0) ** 2
        slope = 10.0 * (cx - 84) / 56.0 ** 2
        big = 4
        fb = ImageFont.truetype(str(ROOT / f"fonts/{SERIF}.ttf"), size * big)
        tile = Image.new("L", (48 * big, 48 * big))
        ImageDraw.Draw(tile).text((24 * big - fb.getlength(c) / 2, (24 - mid) * big), c, font=fb, fill=255)
        tile = tile.rotate(-np.degrees(np.arctan(slope)), Image.BICUBIC)
        tile = tile.resize((max(1, round(48 * squeeze)), 48), Image.LANCZOS)
        g = Image.new("L", layer.size)
        g.paste(tile, (round(cx - tile.width / 2), round(cy - 24)))
        layer = Image.fromarray(np.maximum(np.array(layer), np.array(g)))
        g = Image.new("L", layer.size)
        g.paste(tile, (round(cx - tile.width / 2) + 1, round(cy - 24) + 1))
        layer_shadow = Image.fromarray(np.maximum(np.array(layer_shadow), np.array(g)))
        pen += (adv + track) * squeeze
    alpha = im.getchannel("A")
    im.paste((24, 20, 14, 255), (0, 0), layer_shadow)
    im.paste((238, 214, 190, 255), (0, 0), layer)
    im.putalpha(alpha)
    save(name, im)


# ---- shop windows -----------------------------------------------------------

def window(name, labels, areas):
    """Wood put back under the old labels, then white letters with a black shadow.

    WINDOW04 has a band of bare board (rows 24..41) across its whole width. Its rows, mirrored, replace
    every lettered row column for column, so the grain and the left-to-right shading stay continuous.
    """
    a = np.array(original(name))
    wood = np.array(original("GRAPH.GRP/WINDOW04.DIV"))[24:42, :, :3]
    tile = np.concatenate([wood, wood[::-1]])
    out = a.copy()
    for x0, y0, x1, y1 in areas:
        for y in range(y0, y1):
            out[y, x0:x1, :3] = tile[(y + 9) % len(tile), x0:x1]
    im = Image.fromarray(out)
    for text, x, y, width in labels:
        m = mask(text, SANS, 14, width)
        put(im, m, (x, y), (255, 255, 255, 255), (8, 0, 0, 255), ((1, 1), (2, 2)))
    save(name, im)


def windows():
    for name, question in (("GRAPH.GRP/WINDOW04.DIV", "How many will you buy?"),
                           ("GRAPH.GRP/WINDOW07.DIV", "How many will you sell?")):
        window(name,
               [(question, 7, 6, 172), ("Owned", 10, 46, 46), ("Total", 90, 46, 36), ("Money", 67, 66, 48)],
               [(4, 4, 144, 24), (4, 42, 144, 81)])
    window("GRAPH.GRP/WINDOW05.DIV",
           [("Is this all right?", 8, 8, 136), ("Yes", 36, 29, 60), ("No", 36, 46, 60)],
           [(4, 4, 143, 60)])


# ---- action game instructions -------------------------------------------------

def outlined(im, text, x, y, width, size=13):
    m = mask(text, SANS, size, width)
    put(im, m, (x, y), (255, 255, 255, 255), outline=(16, 16, 16, 255))
    return m.width


def square(im, x, y):
    d = ImageDraw.Draw(im)
    d.rectangle((x, y, x + 11, y + 11), outline=(32, 16, 24, 255), width=1)
    d.rectangle((x + 1, y + 1, x + 10, y + 10), outline=(248, 168, 200, 255), width=2)
    d.rectangle((x + 3, y + 3, x + 8, y + 8), outline=(32, 16, 24, 255), width=1)


def explain(name, text_rects, title_rect, icons=()):
    a = np.array(original(name))
    dark = (lum(a) < 190) & boxes(a.shape[:2], text_rects)
    pink = (a[..., 0].astype(int) - a[..., 1] > 30) & boxes(a.shape[:2], text_rects)
    keep = boxes(a.shape[:2], icons)  # controller art the old letters sit close to
    old = grow(dark | pink, 5) & ~keep
    a[keep] = (255, 255, 255, 255)  # dark icon pixels must not bleed into the repair
    im = inpaint(Image.fromarray(a), old, 4)
    b = np.array(im)
    b[keep] = np.array(original(name))[keep]
    im = Image.fromarray(b)

    a = np.array(im)
    r, b = a[..., 0].astype(int), a[..., 2].astype(int)
    blue = ((b - r > 30) | (lum(a) > 175)) & boxes(a.shape[:2], [title_rect])
    return inpaint(im, grow(blue, 5), 4)


def title(im, rect):
    x0, y0, x1, y1 = rect
    m = mask("How to Play", SERIF, 27, x1 - x0 - 6)
    h = m.height
    ramp = np.zeros((h, m.width, 4), np.uint8)
    for y in range(h):
        t = y / max(1, h - 1)
        top, bottom = np.array((224, 232, 255)), np.array((32, 40, 200))
        ramp[y, :, :3] = top + (bottom - top) * t
        ramp[y, :, 3] = 255
    at = ((x0 + x1 - m.width) // 2, (y0 + y1 - h) // 2)
    put(im, m, at, (8, 8, 40, 255), outline=(8, 8, 40, 255))
    put(im, m, at, Image.fromarray(ramp))


def instructions():
    name = "DACT.BIN/EXPLAIN.TIM"
    head = (8, 188, 140, 228)
    im = explain(name, [(12, 53, 160, 69), (18, 105, 152, 123)], head)
    outlined(im, "Move with left and right", 16, 55, 160)
    square(im, 20, 108)
    outlined(im, "button to attack!", 36, 108, 130)
    title(im, head)
    save(name, im)

    name = "DACT.BIN/EXPLAIN2.TIM"
    head = (176, 186, 314, 228)
    im = explain(name, [(132, 52, 281, 68), (137, 87, 318, 103), (137, 111, 274, 129), (135, 137, 268, 157)], head,
                 icons=[(136, 18, 180, 51), (134, 69, 165, 86)])
    outlined(im, "Move with left and right.", 136, 55, 160)
    square(im, 140, 89)
    outlined(im, "button to attack.", 156, 89, 130)
    outlined(im, "Take down 99 of them,", 141, 115, 150)
    outlined(im, "and I'll face you myself.", 139, 142, 154)
    title(im, head)
    save(name, im)


# ---- blackjack banners --------------------------------------------------------

def blackjack():
    for n, text in ((10, "Blackjack"), (11, "Five Down")):
        name = f"MMG.BIN/BJ.BIN#{n}"
        a = np.array(original(name))
        out = a.copy()
        for x in range(a.shape[1]):
            out[:, x] = a[:, (0, 1, 95, 94)[x % 4]]
        im = Image.fromarray(out)
        m = mask(text, SANS, 15, 90)
        put(im, m, ((96 - m.width) // 2, (16 - m.height) // 2), (66, 99, 239, 255))
        save(name, im)


def main():
    stacked("DKGT.BIN/AP_0.TIM", ["Sound", "Vibration", "Volume", "Message Speed", "Window", "Exit"], 13)
    stacked("DKGT.BIN/AP_4.TIM", ["Normal", "Clear"], 13)
    sound_icons()
    title_buttons()
    credits()
    warning()
    banner("GRAPH.GRP/N-827.DIV", "Harkilias", 17, 4.0)
    banner("GRAPH.GRP/N-828.DIV", "Dragon Sanctuary", 15)
    windows()
    instructions()
    blackjack()


if __name__ == "__main__":
    main()
