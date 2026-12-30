"""Gocha Chill episode: hand-drawn sound effects, speech bubbles and the episode's title card.

    python -X utf8 tools/gfx_sfx.py    -> gfx/out/sfx/

Text is erased and redrawn; splashes, motion lines, swirls, bursts and the frog stay the original pixels.
"""
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from gfx import OUT, ROOT, original, png

S = 4
ROUND, BRUSH, HAND, RAGGED = "LilitaOne-Regular", "Knewave-Regular", "PatrickHand-Regular", "PermanentMarker-Regular"


def name_of(n):
    return f"GRAPH.GRP/{n}.DIV"


def load(n):
    return original(name_of(n))


def save(n, im):
    im.save(OUT / "sfx" / png(name_of(n)))


def hard(mask):
    return mask.point(lambda a: 255 if a >= 128 else 0)


def grow(mask, radius):
    """Round dilation; radius in picture pixels."""
    if radius <= 0:
        return mask
    out = mask.copy()
    for scale in (1.0, 0.66, 0.33):
        for k in range(32):
            t = math.tau * k / 32
            moved = Image.new("L", mask.size, 0)
            moved.paste(mask, (round(radius * S * scale * math.cos(t)), round(radius * S * scale * math.sin(t))))
            out = ImageChops.lighter(out, moved)
    return out


def letters(size, words, font, weight, track=0.07):
    """Supersampled mask. words: (text, centre x, centre y, width, height, degrees counter-clockwise)."""
    out = Image.new("L", (size[0] * S, size[1] * S), 0)
    face = ImageFont.truetype(str(ROOT / f"fonts/{font}.ttf"), 200)
    for text, cx, cy, w, h, turn in words:
        # letter by letter with air between, so that outlines do not run the letters together
        m = Image.new("L", (round(face.getlength(text) + 200 * (track * len(text) + 1)), 400), 0)
        pen, x = ImageDraw.Draw(m), 60
        for ch in text:
            pen.text((x, 80), ch, font=face, fill=255)
            x += face.getlength(ch) + 200 * track
        m = m.crop(m.getbbox())
        m = m.resize((round((w - 2 * weight) * S), round((h - 2 * weight) * S)), Image.LANCZOS)
        pad = round(weight * S) + 2
        wide = Image.new("L", (m.width + 2 * pad, m.height + 2 * pad), 0)
        wide.paste(m, (pad, pad))
        wide = grow(wide, weight).rotate(turn, Image.BICUBIC, expand=True)
        out.paste(255, (round(cx * S - wide.width / 2), round(cy * S - wide.height / 2)), wide)
    return out


def strokes(size, lines, width):
    """Supersampled mask of round-ended marker strokes through the points."""
    out = Image.new("L", (size[0] * S, size[1] * S), 0)
    pen = ImageDraw.Draw(out)
    r = width * S / 2
    for points in lines:
        big = [(x * S, y * S) for x, y in points]
        pen.line(big, fill=255, width=round(width * S), joint="curve")
        for x, y in (big[0], big[-1]):
            pen.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return out


def paint(im, mask, fill, outlines=()):
    """fill, then outlines from the inside out as (colour, width)."""
    total = sum(width for _, width in outlines)
    for colour, width in reversed(outlines):
        im.paste(colour + (255,), (0, 0), hard(grow(mask, total).resize(im.size, Image.BOX)))
        total -= width
    im.paste(fill + (255,), (0, 0), hard(mask.resize(im.size, Image.BOX)))
    return im


def erase(im, where):
    """Make transparent every pixel where(x, y, colour) says is old lettering."""
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3] and where(x, y, px[x, y]):
                px[x, y] = (0, 0, 0, 0)
    return im


def parts_of(im):
    w, h = im.size
    px = im.load()
    seen = set()
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or not px[x, y][3]:
                continue
            seen.add((x, y))
            todo, part = [(x, y)], []
            while todo:
                a, b = todo.pop()
                part.append((a, b))
                for c in ((a+1, b), (a-1, b), (a, b+1), (a, b-1)):
                    if 0 <= c[0] < w and 0 <= c[1] < h and c not in seen and px[c][3]:
                        seen.add(c)
                        todo.append(c)
            yield part


def drop_parts(im, gone):
    """Erase the connected shapes for which gone(left, top, right, bottom, pixels) is true."""
    px = im.load()
    for part in list(parts_of(im)):
        xs, ys = zip(*part)
        if gone(min(xs), min(ys), max(xs), max(ys), part):
            for p in part:
                px[p] = (0, 0, 0, 0)
    return im


def blank(n):
    return Image.new("RGBA", load(n).size)


def effect(n, im, words, font, weight, fill, outlines, track=0.07):
    save(n, paint(im, letters(im.size, words, font, weight, track), fill, outlines))


def spikes(im, mask, total, colour, every=6, length=5):
    """Short bristles standing off the outline, as on the scream."""
    edge = hard(grow(mask, total).resize(im.size, Image.BOX))
    soft = edge.filter(ImageFilter.GaussianBlur(3))
    rim = ImageChops.subtract(edge, edge.filter(ImageFilter.MinFilter(3)))
    a, s, pen = rim.load(), soft.load(), ImageDraw.Draw(im)
    taken = []
    for y in range(3, im.height - 3):
        for x in range(3, im.width - 3):
            if not a[x, y] or any((x - p) ** 2 + (y - q) ** 2 < every ** 2 for p, q in taken):
                continue
            dx, dy = s[x - 3, y] - s[x + 3, y], s[x, y - 3] - s[x, y + 3]
            d = math.hypot(dx, dy)
            if d < 8:
                continue
            taken.append((x, y))
            pen.line((x, y, x + dx / d * length, y + dy / d * length), fill=colour + (255,), width=1)


def bubble(n, box, words, colour, weight=0.2, paper=(255, 255, 255), balloon=None):
    """Clear the writing inside a bubble (box) and write again, blended into the paper."""
    im = load(n)
    px = im.load()
    inside = Image.new("L", im.size, 0)
    if balloon:                  # a slanted balloon over the frog: only greys inside it are writing
        ImageDraw.Draw(inside).polygon(balloon, fill=255)
    elif box:
        inside.paste(255, box)
    else:                        # bordered bubble: the biggest white shape, with the writing that holes it
        white = Image.new("RGBA", im.size)
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][3] and min(px[x, y][:3]) > 200:
                    white.putpixel((x, y), (255, 255, 255, 255))
        solid = Image.new("L", (im.width + 2, im.height + 2), 0)
        for p in max(parts_of(white), key=len):
            solid.putpixel((p[0] + 1, p[1] + 1), 255)
        ImageDraw.floodfill(solid, (0, 0), 128)
        inside = solid.crop((1, 1, im.width + 1, im.height + 1)).point(lambda v: 0 if v == 128 else 255)
    for y in range(im.height):
        for x in range(im.width):
            c = px[x, y]
            tint = max(c[:3]) - min(c[:3])
            coloured = not box and not balloon and tint > 25
            # pinholes inside a bordered bubble are transparent in the original: fill those too
            solid_here = c[3] or (not box and not balloon and inside.getpixel((x, y)))
            if solid_here and (coloured or(inside.getpixel((x, y)) and (not balloon or tint < 60))):
                px[x, y] = paper + (255,)
    mask = letters(im.size, words, HAND, weight).resize(im.size, Image.BOX)
    mask = mask.point(lambda a: min(255, a * 5 // 4))
    im.paste(colour + (255,), (0, 0), mask)
    save(n, im)


def bubbles():
    ink, blue = (16, 16, 16), (0, 0, 255)
    croak = [(5, 17), (10, 13), (20, 13), (28, 15), (38, 18), (45, 22), (50, 26), (53, 33), (42, 32), (30, 30), (15, 28), (6, 24)]
    for n in ("KE003_0", "KE004_0"):
        bubble(n, None, [("Mmrph", 25, 23.5, 34, 10, -13)], ink, 0.15, balloon=croak)
    bubble("KK036_0", (0, 0, 54, 20), [("Mmrph", 23, 9.5, 36, 11, -9)], ink)
    bubble("KK006_0", None, [("A puddle", 34, 15, 56, 15, 0)], blue, 0.3)
    bubble("KK007_0", None, [("A puddle?", 40, 15, 66, 15, -2)], blue, 0.3)
    bubble("KK026_0", None, [("Haah", 26, 16, 34, 14, -3)], ink, 0.3)
    bubble("KK030_0", (3, 3, 57, 29), [("All of it", 30, 15, 50, 16, -6)], (255, 66, 74), 0.3)
    bubble("KK033_0", None, [("Mrph", 26, 13, 33, 12, 0)], ink, 0.3)


def sounds():
    n = "KK001_0"   # two halves that move apart, motion lines between
    im = drop_parts(load(n), lambda l, t, r, b, p: t < 20)
    effect(n, im, [("Hop", 21, 21, 35, 29, 12), ("Up!", 117, 21, 34, 29, -12)], HAND, 0.7,
           (255, 255, 255), [((0, 0, 255), 2)])

    n = "KK005_0"
    im = erase(load(n), lambda x, y, c: (c[1] > 210 and c[0] < 90) or (c[2] > 200 and c[1] < 90))
    effect(n, im, [("Splash!", 110, 27, 86, 31, 17)], HAND, 0.9, (0, 255, 255), [((0, 0, 255), 2)])

    n = "KK008_0"
    im = blank(n)
    mask = letters(im.size, [("Eeek!", 62, 36, 108, 50, 6)], HAND, 1.4, 0.12)
    spikes(im, mask, 3, (99, 0, 189))
    save(n, paint(im, mask, (255, 255, 0), [((99, 0, 189), 3)]))

    n = "KK009_0"   # the two slashes on the right stay
    im = drop_parts(load(n), lambda l, t, r, b, p: r < 80)
    effect(n, im, [("Thud!", 34, 48, 90, 42, -74)], HAND, 1.3, (99, 0, 189), [((255, 255, 0), 3.5)])

    n = "KK010_0"
    effect(n, blank(n), [("Chomp!", 68, 30, 127, 49, 4)], RAGGED, 0.6, (255, 0, 0), [((8, 8, 8), 2.3)])

    n = "KK012_0"   # column of lettering between the slashes and squiggles
    im = drop_parts(load(n), lambda l, t, r, b, p: r < 85 and l > 25)
    effect(n, im, [("Splat!", 55, 57, 108, 38, -76)], HAND, 1.5, (0, 255, 0), [((247, 99, 16), 3)])

    n = "KK013_0"   # the rolling loop stays
    im = drop_parts(load(n), lambda l, t, r, b, p: (l, t) == (29, 1) or l >= 70)
    effect(n, im, [("Roll!", 66, 46, 86, 33, -61)], HAND, 1.2, (0, 33, 16), [((247, 99, 16), 3)])

    n = "KK014_0"
    im = blank(n)
    lines = strokes(im.size, [[(7, 60), (40, 46), (90, 29), (130, 17), (163, 6)],
                              [(17, 96), (70, 93), (120, 87), (173, 82)]], 7)
    paint(im, lines, (0, 255, 255), [((57, 8, 16), 3)])
    wave = strokes(im.size, [[(179, 58), (187, 48), (196, 43), (204, 50), (213, 51), (236, 39)]], 7)
    paint(im, wave, (0, 255, 255), [((57, 8, 16), 3)])
    effect(n, im, [("Kero-ppa", 103, 58, 150, 40, 13)], HAND, 1.3, (0, 255, 255), [((57, 8, 16), 3)])

    n = "KK025_0"   # the drop in the water stays
    im = erase(load(n), lambda x, y, c: y < 48)
    effect(n, im, [("Plop!", 64, 22, 90, 39, -3)], HAND, 1.3, (82, 181, 107), [((0, 0, 255), 2.3)])

    n = "KK031_0"
    effect(n, blank(n), [("Gwah!", 56, 28, 101, 45, 3)], BRUSH, 0.8, (255, 255, 0), [((255, 0, 0), 3.5)])

    n = "KK034_0"   # small wavering letters down the right side
    effect(n, blank(n), [("Wob", 101, 15, 27, 18, -12), ("ble", 99, 52, 22, 20, 10)], HAND, 0.4,
           (0, 0, 255), [((57, 57, 140), 0.8)])

    n = "KK035_0"
    im = blank(n)
    mask = letters(im.size, [("The", 64, 45, 100, 62, 3), ("End", 187, 45, 100, 62, -3)], HAND, 2, 0.12)
    save(n, paint(im, mask, (0, 181, 231), [((255, 255, 0), 2.3), ((214, 0, 99), 4), ((255, 255, 255), 4.5)]))

    n = "KK054_0"
    im = blank(n)
    lines = strokes(im.size, [[(42, 4), (80, 5), (118, 11), (148, 13)],
                              [(47, 59), (70, 56), (100, 49), (155, 47)]], 4.5)
    paint(im, lines, (255, 214, 0), [((214, 0, 99), 2)])
    effect(n, im, [("Ding-dong!", 80, 30, 142, 28, 1)], HAND, 0.9, (255, 214, 0), [((214, 0, 99), 2.5)])

    n = "KK056_0"
    effect(n, blank(n), [("Jolt!", 31, 43, 79, 33, -62)], HAND, 1.3, (0, 214, 181), [((107, 148, 82), 2.5)])

    n = "KK063_0"
    effect(n, blank(n), [("Clack!", 24, 46, 86, 34, -79)], HAND, 0.9, (255, 231, 115), [((255, 0, 255), 2.5)])

    n = "KK062_0"   # the black swirls stay
    im = drop_parts(load(n), lambda l, t, r, b, p: sum(
        1 for q in p if (lambda c: c[2] > 60 and c[0] > 50 and c[1] < 40)(load(n).getpixel(q))) > 40)
    effect(n, im, [("Momoo~n", 105, 61, 138, 44, 0)], HAND, 1.6, (82, 0, 90), [((255, 214, 0), 3)])


def crash():
    """The burst behind the lettering is rebuilt where the old letters covered it."""
    n = "KK053_0"
    src = load(n)
    star = [(43, 17), (86, 30), (94, 2), (103, 29), (136, 22), (150, 30), (168, 25), (171, 47), (218, 4),
            (189, 66), (196, 72), (188, 85), (170, 92), (192, 137), (136, 108), (125, 118), (110, 106),
            (93, 146), (90, 127), (74, 126), (68, 116), (52, 105), (65, 84), (52, 71), (60, 55)]
    under = blank(n)
    pen = ImageDraw.Draw(under)
    pen.polygon(star, fill=(255, 255, 255, 255))
    pen.line(star + star[:1], fill=(115, 115, 115, 255), width=2)
    old, out, base = src.load(), blank(n), under.load()
    res = out.load()
    text = Image.new("L", src.size, 0)
    for y in range(src.height):
        for x in range(src.width):
            r, g, b, a = old[x, y]
            if a and ((r > 90 and g < 90 and b < 90) or (g > r + 15 and r < 90)):
                text.putpixel((x, y), 255)
    text = text.filter(ImageFilter.MaxFilter(5))
    for y in range(src.height):
        for x in range(src.width):
            res[x, y] = base[x, y] if text.getpixel((x, y)) else old[x, y]
    words = [("Clatter", 101, 50, 176, 52, 8), ("Ker-crash!!", 127, 101, 208, 50, 9)]
    res = out.load()                             # close the outline round whatever was rebuilt
    edge = [(x, y) for y in range(1, src.height - 1) for x in range(1, src.width - 1)
            if res[x, y][3] and min(res[x, y][:3]) > 230
            and any(not res[p][3] for p in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)))]
    for p in edge:
        res[p] = (115, 115, 115, 255)
    effect(n, out, words, RAGGED, 0.7, (255, 0, 0), [((0, 57, 33), 2.5)])


def flower(pen, x, y, colour):
    for k in range(5):
        t = math.radians(72 * k - 90)
        cx, cy = x + 11.5 * math.cos(t), y + 10.5 * math.sin(t)
        pen.ellipse((cx - 10, cy - 9.5, cx + 10, cy + 9.5), fill=colour + (255,))
    pen.ellipse((x - 8, y - 7.5, x + 8, y + 7.5), fill=(222, 222, 0, 255))


def title_card():
    """LO031: orange stick lettering with rivets over a flower bed, the little head on top."""
    n = "LO031"
    src = load(n)
    sky = src.getpixel((8, 8))
    back = Image.new("RGBA", src.size, sky)
    pen = ImageDraw.Draw(back)
    for x, y, r in ((270, 6, 17), (292, 8, 14), (282, 22, 13), (18, 75, 13), (8, 84, 10), (121, 114, 10),
                    (313, 124, 13), (80, 35, 12)):
        pen.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))
    red, pink, navy, green = (222, 49, 0), (189, 0, 165), (33, 0, 123), (0, 123, 16)
    for x, y, colour in ((285, 83, navy), (34, 96, red), (65, 105, pink), (133, 104, navy), (96, 113, red),
                         (160, 113, green), (192, 104, pink), (227, 106, red), (268, 113, pink)):
        flower(pen, x, y, colour)

    old, new = src.load(), back.load()
    lettering = Image.new("L", src.size, 0)
    seed = lettering.load()
    for y in range(12, 112):
        for x in range(28, 292):
            r, g, b, _ = old[x, y]
            orange = r > 240 and 90 < g < 150 and b < 40
            cream = r > 240 and g > 235 and 200 < b < 250
            rose = r > 240 and 130 < g < 215 and 140 < b < 225
            if orange or cream or rose:
                seed[x, y] = 255
    # the whole silhouette of the old logo, gaps between its strokes included
    shape = lettering.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.MinFilter(7))
    out = src.copy()
    out.paste(back, (0, 0), shape)
    mask = letters(src.size, [("Gocha", 93, 60, 130, 66, 4), ("Chill", 234, 61, 100, 68, -4)], ROUND, 0.6)
    paint(out, mask, (255, 123, 0), [((214, 49, 0), 2), ((255, 247, 230), 5), ((255, 165, 173), 3)])
    # rivets where the letters have meat: a scattering, well apart
    core = hard(mask.resize(src.size, Image.BOX)).filter(ImageFilter.MinFilter(9)).load()
    pen, taken = ImageDraw.Draw(out), []
    for y in range(30, 95, 2):
        for x in range(32, 290, 2):
            if core[x, y] and all((x - p) ** 2 + (y - q) ** 2 > 27 ** 2 for p, q in taken):
                taken.append((x, y))
                pen.ellipse((x - 2, y - 2, x + 3, y + 3), fill=(123, 33, 0, 255))
    head = src.crop((137, 29, 168, 49))
    oval = Image.new("L", head.size, 0)
    ImageDraw.Draw(oval).ellipse((0, 0, head.width - 1, head.height - 1), fill=255)
    skin = head.load()
    face = Image.new("L", head.size, 0)
    ImageDraw.Draw(face).ellipse((5, 2, head.width - 6, head.height - 2), fill=255)
    for y in range(head.height):                        # leave the old strokes around the head behind
        for x in range(head.width):
            if face.getpixel((x, y)):
                continue
            r, g, b, _ = skin[x, y]
            if (r > 240 and 90 < g < 150 and b < 40) or (r > 240 and g > 235 and 200 < b < 250):
                oval.putpixel((x, y), 0)
    out.paste(head, (149, 24), oval)
    save(n, out)


def main():
    (OUT / "sfx").mkdir(parents=True, exist_ok=True)
    bubbles()
    sounds()
    crash()
    title_card()


if __name__ == "__main__":
    main()
