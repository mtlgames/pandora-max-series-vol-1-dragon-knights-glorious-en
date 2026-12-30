"""The *Yami no Sanagi* (Chrysalis of Darkness) trailer cards: gfx/out/sanagi/ from the originals.

    python -X utf8 tools/gfx_sanagi.py

The boxes follow the sprite rects in DKGD_O.BIN: Y0000 is four 128x128 quadrants; Y0008 is shown as
(0,0,184,170) and (184,0,136,170), then (0,170,50,70) is zoomed over the last word as a copy of it;
Y0011 comes in as six 18 px columns, right to left, so its lines are turned a quarter and keep those columns.
"""
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from gfx import OUT, ROOT, original, png

SERIF, NARROW = "LiberationSerif-Bold", "LiberationSansNarrow-Bold"
WHITE, BLACK, RED = (255, 255, 255, 255), (0, 0, 0, 255), (247, 0, 0, 255)


def font(name, size):
    return ImageFont.truetype(str(ROOT / f"fonts/{name}.ttf"), size)


def word(text, w, h, name=SERIF):
    """Mask of the text stretched to exactly w x h: the originals are tall, narrow letters."""
    f = font(name, 160)
    l, t, r, b = f.getbbox(text)
    m = Image.new("L", (r - l, b - t))
    ImageDraw.Draw(m).text((-l, -t), text, font=f, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def line(text, height, width, name=SERIF):
    """Mask of a sentence with letters `height` px from cap to descender, condensed to at most `width`."""
    f = font(name, 160)
    l, _, r, _ = f.getbbox(text)
    t, b = f.getbbox("Ahy")[1], f.getbbox("Ahy")[3]
    m = Image.new("L", (r - l, b - t))
    ImageDraw.Draw(m).text((-l, -t), text, font=f, fill=255)
    w = min(width, max(1, round(m.width * height / m.height)))
    return m.resize((w, height), Image.LANCZOS)


def put(mask, part, x, y):
    mask.paste(ImageChops.lighter(mask.crop((x, y, x + part.width, y + part.height)), part), (x, y))


def centred(mask, part, y):
    put(mask, part, (mask.width - part.width) // 2, y)


def solid(mask, colour=WHITE):
    """Antialiased letters on opaque black."""
    im = Image.new("RGBA", mask.size, BLACK)
    im.paste(colour, (0, 0), mask)
    return im


def cut_out(mask, edge=True):
    """Letters on a transparent ground, with the originals' thin dark edge."""
    hard = mask.point(lambda a: 255 if a >= 100 else 0)
    alpha = hard.filter(ImageFilter.MaxFilter(3)) if edge else hard
    im = Image.merge("RGBA", (mask, mask, mask, alpha))
    return im


def y0000():
    m = Image.new("L", (256, 256))
    for x, y, w, h in ((3, 12, 120, 104), (16, 148, 98, 86), (161, 50, 60, 40), (173, 193, 38, 24)):
        put(m, word("DARK", w, h), x, y)
    return solid(m)


def y0001():
    im = Image.new("RGBA", (320, 240), BLACK)
    for text, y, colour, h in (("Who", 66, RED, 44), ("am I...?", 128, WHITE, 44)):
        m = Image.new("L", im.size)
        centred(m, line(text, h, 240), y)
        im.paste(colour, (0, 0), m)
    return im


def y0002():
    m = Image.new("L", (320, 240))
    put(m, word("Where is this...?", 308, 74), 6, 90)
    return solid(m)


def y0003():
    m = Image.new("L", (320, 240))
    put(m, word("DARK", 296, 212), 12, 14)
    return solid(m)


def tiles(cw, ch, w, h):
    m = Image.new("L", (320, 240))
    part = word("DARK", w, h)
    for y in range(3, 240, ch):
        for x in range((320 % cw) // 2 + (cw - w) // 2, 320 - w + 1, cw):
            m.paste(part, (x, y))  # the last row runs off the bottom, as in the original
    return solid(m)


def y0008():
    m = Image.new("L", (320, 240))
    put(m, line("Assaulting your senses:", 46, 176), 5, 96)
    put(m, word("PURE", 58, 58), 197, 90)
    put(m, word("TERROR", 48, 58), 262, 90)
    # the zoomed copy: same pixels, at u-261, v+81
    m.paste(m.crop((261, 89, 311, 149)), (0, 170))
    return cut_out(m)


def y0009():
    part = word("THUD!", 270, 180)
    slant = 0.28
    wide = part.width + int(part.height * slant)
    part = part.transform((wide, part.height), Image.AFFINE, (1, slant, -part.height * slant, 0, 1, 0), Image.BICUBIC)
    m = Image.new("L", (320, 240))
    put(m, part, (320 - wide) // 2, 28)
    return cut_out(m)


def y0010():
    m = Image.new("L", (320, 48))
    centred(m, line("Surrender everything to the darkness.", 21, 312), 2)
    centred(m, line("Then... you will find such peace.", 21, 312), 25)
    return solid(m, (239, 0, 0, 255))


def y0011():
    m = Image.new("L", (116, 220))
    lines = ("Darkness slowly eats away at your mind.",
             "Its tricks are woven through every corner.",
             "Can you solve them all...?",
             "Twist upon twist: unseen terror and truth.",
             "And the more of the truth you see,",
             "the more surely you will regret and despair.")
    for i, text in enumerate(lines):
        part = line(text, 15, 216, NARROW).rotate(-90, expand=True)
        put(m, part, 91 - 18 * i, 2)
    return solid(m)


def y0012():
    m = Image.new("L", (320, 60))
    centred(m, line("Spring 2000: a very special terror", 27, 314), 3)
    centred(m, line("is coming to you...", 27, 314), 31)
    return solid(m)


def room_text():
    m = Image.new("L", (320, 240))
    centred(m, line("Trapped in a perfectly sealed room,", 54, 300), 62)
    centred(m, line("with no memory of who you are...", 54, 300), 132)
    return m


def grain(size, cell, seed):
    rnd = random.Random(seed)
    w, h = size[0] // cell[0] + 1, size[1] // cell[1] + 1
    small = Image.new("L", (w, h))
    small.putdata([rnd.randrange(256) for _ in range(w * h)])
    return small.resize((w * cell[0], h * cell[1]), Image.BICUBIC).crop((0, 0, *size))


def swirl(mask, twist, cx=160, cy=120, reach=170):
    out = Image.new("L", mask.size)
    src, dst = mask.load(), out.load()
    for y in range(mask.height):
        for x in range(mask.width):
            dx, dy = x - cx, (y - cy) * 1.4
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx) + twist * max(0.0, 1 - r / reach) ** 1.5
            u, v = int(round(cx + r * math.cos(a))), int(round(cy + r * math.sin(a) / 1.4))
            if 0 <= u < mask.width and 0 <= v < mask.height:
                dst[x, y] = src[u, v]
    return out


def shaded(mask, noise, low, high):
    """Grey streaked letters on a transparent ground."""
    grey = noise.point(lambda n: max(8, min(255, low + (high - low) * n // 255)))
    alpha = mask.point(lambda a: 255 if a >= 80 else 0)
    body = ImageChops.multiply(grey, mask.point(lambda a: min(255, a * 2)))
    return Image.merge("RGBA", (body, body, body, alpha))


def ms(n):
    text = room_text()
    if n == 3:
        return solid(text)
    low, high = ((-60, 210), (-20, 280), (40, 320))[n]
    twist = (6.0, 2.8, 1.1)[n]
    streaks = swirl(grain((320, 240), (9, 3), 10 + n), twist)
    return shaded(swirl(text, twist), streaks, low, high)


def yam(n):
    """Drops that gather into the sentence over five frames."""
    text = Image.new("L", (320, 100))
    put(text, word("Darkness... swallows all.", 296, 68), 12, 12)
    if n == 5:
        return solid(text)
    cover = (0.16, 0.36, 0.56, 0.76, 0.93)[n]
    drops = grain((320, 100), (4, 11), 40)
    values = sorted(p for p, a in zip(drops.getdata(), text.getdata()) if a >= 80)
    cut = values[min(len(values) - 1, int(len(values) * (1 - cover)))]
    mask = ImageChops.multiply(text, drops.point(lambda p: 255 if p >= cut else 0))
    wave = (4, 3, 2, 1, 1)[n]
    bent = Image.new("L", mask.size)
    for x in range(320):
        dy = round(wave * math.sin(x / 7 + n))
        bent.paste(mask.crop((x, 0, x + 1, 100)), (x, dy))
    low, high = ((-40, 140), (-30, 180), (0, 230), (40, 290), (90, 340))[n]
    return shaded(bent, grain((320, 100), (6, 10), 50 + n), low, high)


PICTURES = {
    "Y0000.TIM": y0000, "Y0001.TIM": y0001, "Y0002.TIM": y0002, "Y0003.TIM": y0003,
    "Y0004.TIM": lambda: tiles(80, 50, 74, 44), "Y0005.TIM": lambda: tiles(53, 30, 49, 25),
    "Y0008.TIM": y0008, "Y0009.TIM": y0009, "Y0010.TIM": y0010, "Y0011.TIM": y0011, "Y0012.TIM": y0012,
    **{f"MS.FUS#{n}": (lambda n=n: ms(n)) for n in range(4)},
    **{f"YAM.FUS#{n}": (lambda n=n: yam(n)) for n in range(6)},
}


def main():
    (OUT / "sanagi").mkdir(parents=True, exist_ok=True)
    for name, make in PICTURES.items():
        name = f"DKGD.BIN/{name}"
        im = make()
        if im.size != original(name).size:
            raise ValueError(f"{name}: size {im.size}")
        im.save(OUT / "sanagi" / png(name))
    print(len(PICTURES), "pictures")


if __name__ == "__main__":
    main()
