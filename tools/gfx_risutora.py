"""The *Risutora no Asa* (Layoff Morning) trailer cards: gfx/out/risutora/ from the originals.

    python -X utf8 tools/gfx_risutora.py

The same nineteen captions are stored as LI001-LI019, LIFONT.FUS and LIFONTA+LIFONTB.FUS; DKGD_O.BIN shows the last
two. It cuts LIFONTB#6 into four 60 px bands and LIFONTB#7 into two 120 px halves, so those lines stay in their bands.
LAFONT.FUS gathers the last caption out of dust. TITL and WINL are the logo on its ringed strip.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from gfx import OUT, ROOT, original, png

FONT = str(ROOT / "fonts/Anton-Regular.ttf")
SIZE = (320, 240)
WHITE, BLACK = (255, 255, 255), (16, 16, 16)

# Each caption: (text, centre x or left edge, top, height of a capital with descender, widest, align)
CAPTIONS = [
    [("Great Japan,", 160, 76, 42, 304), ("Great Recession", 160, 124, 42, 304)],
    [("The bubble has burst,", 160, 46, 70, 300), ("the future is pitch black", 160, 123, 70, 300)],
    [("Salarymen are in danger!!", 160, 93, 54, 308)],
    [("One morning, Taizo Ogawara", 160, 80, 38, 304), ("got the tap on the shoulder.", 160, 124, 38, 304)],
    [("Taizo Ogawara, age 46.", 160, 80, 38, 304), ("The world was a cold place.", 160, 124, 38, 304)],
    [("NO WAY", 160, 108, 23, 76)],
    [("NO WAY", 160, 100, 40, 124)],
    [("NO WAY", 160, 80, 80, 244)],
    [("NO LAYOFF", 160, 38, 80, 296), ("FOR ME!!", 160, 123, 80, 296)],
    [("...That's it. I'll build a bomb.", 8, 73, 44, 296, "left"),
     ("Then I'll blow up the company.", 312, 126, 44, 280, "right")],
    [("BLAME THE COMPANY", 160, 74, 92, 300)],
    [("BLAME THE POLITICIANS", 160, 74, 92, 304)],
    [("BLAME JAPAN", 160, 74, 92, 300)],
    [("Putting his bomb plot into action:", 160, 17, 50, 300), ("\u201cThe Man Who Stole the Sun\u201d:", 160, 96, 50, 290),
     ("Taizo Ogawara.", 160, 176, 50, 260)],
    [("BUT THEN...", 160, 38, 164, 300)],
    [("Someone got to the office first.", 20, 12, 43, 292, "left"),
     ("Terrorists have seized the company,", 20, 70, 43, 292, "left"),
     ("and like it or not, he has to fight:", 20, 128, 43, 292, "left"),
     ("a laid-off man's very own Die Hard.", 20, 186, 43, 292, "left")],
    [("TAIZO, AGE 46", 160, 46, 72, 296), ("Can he save the company that dumped him!?", 160, 150, 48, 310)],
    [("After \u201cDragon Knights Glorious,\u201d", 160, 25, 56, 304),
     ("Takeo Iijima brings every salaryman", 160, 92, 56, 304),
     ("the soul-healing game he craves!!", 160, 159, 56, 304)],
    [("For the happiness of Japan's salarymen,", 160, 80, 38, 308), ("descending in spring 2000.", 160, 124, 38, 308)],
]


def line(text, height, widest):
    """Mask of the line: `height` px from capital to descender, between 0.6 and `widest` px as the letters allow."""
    f = ImageFont.truetype(FONT, 160)
    l, _, r, _ = f.getbbox(text)
    _, t, _, b = f.getbbox("Ahy")
    t = min(t, f.getbbox(text)[1])
    m = Image.new("L", (r - l, b - t))
    ImageDraw.Draw(m).text((-l, -t), text, font=f, fill=255)
    natural = m.width * height / m.height
    return m.resize((min(widest, max(1, round(natural * 1.1))), height), Image.LANCZOS)


def text_mask(caption):
    m = Image.new("L", SIZE)
    for text, x, y, h, widest, *align in CAPTIONS[caption]:
        part = line(text, h, widest)
        left = {"left": x, "right": x - part.width}.get(align[0] if align else "", x - part.width // 2)
        m.paste(part, (left, y), part)
    return m


def hard(mask, at=100):
    return mask.point(lambda a: 255 if a >= at else 0)


def card(caption):
    """White letters with a dark edge on nothing."""
    mask = text_mask(caption)
    return Image.merge("RGBA", (mask, mask, mask, hard(mask).filter(ImageFilter.MaxFilter(3))))


def cut_card(caption):
    """The reversed card: letters cut out of white."""
    mask = text_mask(caption)
    hole = hard(mask, 128)
    edge = hole.filter(ImageFilter.MaxFilter(3))
    im = Image.new("RGB", SIZE, WHITE)
    im.paste(BLACK, (0, 0), edge)
    im.putalpha(hole.point(lambda a: 255 - a))
    return im


def caption(i):
    return cut_card(i) if i == 13 else card(i)


def dust(frame):
    """LAFONT: the last caption arriving as scattered grains, sharp at frame 6."""
    if frame == 6:
        return card(18)
    sx, sy = ((34, 22), (20, 12), (9, 5), (3, 2), (1.4, 0.8), (0.7, 0.3))[frame]
    solid = card(18)
    src = solid.load()
    out = Image.new("RGBA", SIZE)
    dst = out.load()
    rnd = random.Random(frame)
    for y in range(240):
        for x in range(320):
            if src[x, y][3]:
                u, v = x + round(rnd.gauss(0, sx)), y + round(rnd.gauss(0, sy))
                if 0 <= u < 320 and 0 <= v < 240:
                    dst[u, v] = src[x, y]
    return out


# the logo strip: a tilted band ruled with rings 9 px apart
STRIP = [(34, 119), (272, 79), (280, 123), (42, 164)]
CENTRE, TILT = (156.5, 120.5), 9.6
GREY = (148, 148, 148)


def rings(size, centre):
    """The ringed grey, drawn four times as large."""
    s = 4
    im = Image.new("RGB", (size[0] * s, size[1] * s), GREY)
    pen = ImageDraw.Draw(im)
    for k in range(40):
        r = (14 + 9 * k + 0.5) * s
        x, y = centre[0] * s, centre[1] * s
        pen.ellipse((x - r, y - r, x + r, y + r), outline=WHITE, width=s + 1)
    return im


def lettering():
    """'Layoff Morning', leaning and climbing like the original: white, black outline."""
    s = 4
    f = ImageFont.truetype(FONT, 34 * s)
    l, t, r, b = f.getbbox("LAYOFF MORNING", stroke_width=2 * s)
    im = Image.new("RGBA", (r - l, b - t))
    ImageDraw.Draw(im).text((-l, -t), "LAYOFF MORNING", font=f, fill=WHITE, stroke_width=2 * s, stroke_fill=BLACK)
    lean = 0.25
    wide = im.width + int(im.height * lean)
    im = im.transform((wide, im.height), Image.AFFINE, (1, lean, -im.height * lean, 0, 1, 0), Image.BICUBIC)
    im = im.resize((214 * s, 34 * s), Image.LANCZOS)
    return im.rotate(TILT, resample=Image.BICUBIC, expand=True)


def logo(background):
    """The strip with its title, as a 320x240 layer; transparent outside unless a background is given."""
    s = 4
    face = rings(SIZE, CENTRE).convert("RGBA")
    shape = Image.new("L", face.size)
    ImageDraw.Draw(shape).polygon([(x * s, y * s) for x, y in STRIP], fill=255)
    out = Image.new("RGBA", face.size, background)
    out.paste(face, (0, 0), shape)
    title = lettering()
    out.alpha_composite(title, (157 * s - title.width // 2, 121 * s - title.height // 2))
    return out.resize(SIZE, Image.LANCZOS)


def title():
    return logo((*WHITE, 255))


def window():
    """WINL: the same strip laid end to end, row under row."""
    s = 4
    strip = logo((0, 0, 0, 0))
    out = Image.new("RGBA", (320, 90), (*GREY, 255))
    for j in range(-3, 4):
        for i in range(-3, 4):
            x = -11 + i * 237 + j * 142
            y = -83 - i * 43 + j * 24
            if -320 < x < 320 and -240 < y < 90:
                layer = Image.new("RGBA", out.size)
                layer.paste(strip, (x, y))
                out.alpha_composite(layer)
    out.putalpha(255)
    return out


def pictures():
    yield "TITL.TIM", title()
    yield "WINL.TIM", window()
    for i in range(19):
        im = caption(i)
        yield f"LI{i + 1:03}.TIM", im
        yield f"LIFONT.FUS#{i}", im
        yield (f"LIFONTA.FUS#{i}" if i < 9 else f"LIFONTB.FUS#{i - 9}"), im
    for n in range(7):
        yield f"LAFONT.FUS#{n}", dust(n)


def main():
    (OUT / "risutora").mkdir(parents=True, exist_ok=True)
    count = 0
    for name, im in pictures():
        name = f"DKGD.BIN/{name}"
        if im.size != original(name).size:
            raise ValueError(f"{name}: size {im.size}")
        im.save(OUT / "risutora" / png(name))
        count += 1
    print(count, "pictures")


if __name__ == "__main__":
    main()
