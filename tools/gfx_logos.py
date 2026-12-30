"""Logos, two cartoon sound effects and two map banners the survey missed: gfx/out/logos/.

    python -X utf8 tools/gfx_logos.py

The two banners are pixel copies of GRAPH.GRP N-827/N-828, so the finished gfx/out/ui pictures are copied.
"""
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from gfx import OUT, ROOT, original, png

# the kana on the sword blade of the English logo: x, y, w, h, all of it black blade
BLADE = {
    "DKGT.BIN/AP00.TIM": (139, 90, 67, 7),
    "DKGT.BIN/DKG640.TIM": (272, 168, 138, 15),
    "DKGD.BIN/Y002.TIM": (139, 120, 67, 9),
}
BANNERS = {"DATA.GRP/HARUKI_2.PCK/N-827.DIV": "GRAPH.GRP/N-827.DIV",
           "DATA.GRP/D_HOLY.PCK/N-828.DIV": "GRAPH.GRP/N-828.DIV"}


def font(name, size):
    return ImageFont.truetype(str(ROOT / f"fonts/{name}.ttf"), size)


def blade(name):
    """The blade is flat black under the kana."""
    im = original(name)
    x0, y0, w, h = BLADE[name]
    im.paste((0, 0, 0, 255), (x0, y0, x0 + w, y0 + h))
    return im


def title():
    """Chrysalis of Darkness: tall hairline serif, faintly glowing, rising to the right like the original."""
    s = 4
    big = Image.new("L", (320 * s, 240 * s))
    for text, cy, w, h in (("Chrysalis", 82, 208, 80), ("of Darkness", 162, 250, 68)):
        f = font("LiberationSerif-Bold", 100 * s)
        l, t, r, b = f.getbbox(text)
        m = Image.new("L", (r - l, b - t))
        ImageDraw.Draw(m).text((-l, -t), text, font=f, fill=255)
        m = m.resize((w * s, h * s), Image.LANCZOS).filter(ImageFilter.MinFilter(9))  # thins the strokes
        big.paste(m, ((320 - w) * s // 2, cy * s - m.height // 2), m)
    big = big.rotate(4, resample=Image.BICUBIC, center=(160 * s, 120 * s))
    mask = big.resize((320, 240), Image.LANCZOS).point(lambda a: min(255, a * 5 // 4))
    glow = mask.filter(ImageFilter.GaussianBlur(2)).point(lambda a: a // 2)
    light = ImageChops.lighter(mask, glow)
    return Image.merge("RGBA", (light, light, light, Image.new("L", light.size, 255)))


def inpaint(im, mask, rounds=600):
    """Flat cartoon colours: let each colour round the hole spread into it, and take the strongest."""
    px, hole = im.load(), mask.load()
    cells = [(x, y) for y in range(im.height) for x in range(im.width) if hole[x, y]]
    near = {}
    for x, y in cells:
        for u, v in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= u < im.width and 0 <= v < im.height and not hole[u, v]:
                c = tuple(k // 24 for k in px[u, v][:3])
                near.setdefault(c, []).append(px[u, v])
    colours = sorted(near.values(), key=len, reverse=True)[:8]
    keys = [c[len(c) // 2] for c in colours]

    def kind(p):
        return min(range(len(keys)), key=lambda i: sum((a - b) ** 2 for a, b in zip(keys[i][:3], p[:3])))

    best = {c: (0.0, keys[0]) for c in cells}
    inside = set(cells)
    for i, key in enumerate(keys):
        field = {c: 0.0 for c in cells}
        fixed = {}
        around = {}
        for x, y in cells:
            around[x, y] = [(u, v) for u, v in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                            if 0 <= u < im.width and 0 <= v < im.height]
            for u, v in around[x, y]:
                if (u, v) not in inside:
                    fixed[u, v] = 1.0 if kind(px[u, v]) == i else 0.0
        for _ in range(rounds):
            for c in cells:
                n = around[c]
                new = sum(field[p] if p in inside else fixed[p] for p in n) / len(n)
                field[c] += 1.8 * (new - field[c])
        for c in cells:
            if field[c] > best[c][0]:
                best[c] = (field[c], key)
    for c in cells:
        px[c] = best[c][1]


def stamp(im, letter, cx, cy, w, h, angle, fill, line, stroke, fontname="LilitaOne-Regular", cover=None):
    """One outlined comic letter of exactly w x h; `cover` keeps the art that stands in front of it."""
    s = 4
    f = font(fontname, 100 * s)
    l, t, r, b = f.getbbox(letter)
    m = Image.new("L", (r - l, b - t))
    ImageDraw.Draw(m).text((-l, -t), letter, font=f, fill=255)
    core = m.resize(((w - 2 * stroke) * s, (h - 2 * stroke) * s), Image.LANCZOS)
    face = Image.new("L", (w * s, h * s))
    face.paste(core, (stroke * s, stroke * s))
    edge = face.filter(ImageFilter.MaxFilter(2 * stroke * s + 1))
    art = Image.new("RGBA", face.size, (*line, 0))
    art.paste((*line, 255), (0, 0), edge)
    art.paste((*fill, 255), (0, 0), face)
    art = art.rotate(angle, resample=Image.BICUBIC, expand=True)
    art = art.resize((art.width // s, art.height // s), Image.LANCZOS)
    layer = Image.new("RGBA", im.size)
    layer.paste(art, (cx - art.width // 2, cy - art.height // 2))
    if cover:
        layer.putalpha(ImageChops.multiply(layer.getchannel("A"), ImageChops.invert(cover)))
    im.alpha_composite(layer)


def lettering_mask(im, boxes, test, grow):
    mask = Image.new("L", im.size)
    px, out = im.load(), mask.load()
    for x0, y0, x1, y1 in boxes:
        for y in range(y0, y1):
            for x in range(x0, x1):
                if test(*px[x, y][:3]):
                    out[x, y] = 255
    return mask.filter(ImageFilter.MaxFilter(2 * grow + 1))


def hand(im, mask):
    """Close the hand's outline where ん lay over it: tan inside, a black line round it, only within the hole."""
    s = 4
    contour = [(127, 74.5), (114, 77), (104, 83), (98.5, 91), (96, 100), (92.5, 110), (87, 123), (85.5, 132)]
    big = im.resize((im.width * s, im.height * s), Image.NEAREST)
    pen = ImageDraw.Draw(big)
    pen.polygon([(x * s, y * s) for x, y in contour + [(127, 132)]], fill=(231, 181, 107, 255))
    pen.line([(x * s, y * s) for x, y in contour], fill=(0, 0, 0, 255), width=2 * s, joint="curve")
    im.paste(big.resize(im.size, Image.LANCZOS), (0, 0), mask)


def pat():
    """DR00_0: ぽん, a hand coming down on a shoulder."""
    im = original("DKGD.BIN/DR00_0.TIM")

    def text(r, g, b):
        green = g > r + 20 and g > b + 5 and g > 35
        yellow = r > 150 and g > 140 and b < 90 and g > r - 45
        return green or yellow

    mask = lettering_mask(im, [(52, 0, 118, 60), (54, 58, 125, 120)], text, 2)
    inpaint(im, mask)
    hand(im, mask)
    for letter, cx, cy, angle in (("P", 82, 24, 8), ("A", 92, 63, -6), ("T", 84, 101, 9)):
        stamp(im, letter, cx, cy, 40, 44, angle, (222, 198, 33), (0, 74, 49), 4)
    area = (52, 0, 127, 125)  # its rect in gfx/logos.tsv: the soft edge of the last letter's outline ran past it
    whole = original("DKGD.BIN/DR00_0.TIM")
    whole.paste(im.crop(area), area[:2])
    return whole


def sunburst(im, mask, centre):
    """Repaint a hole in the rays: the colour depends on the direction from the centre alone."""
    px, hole = im.load(), mask.load()
    yellow, orange = (247, 206, 41), (214, 90, 16)
    votes = {}
    cx, cy = centre
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = px[x, y][:3]
            if not hole[x, y] and r > 190 and b < 70:
                k = int(math.degrees(math.atan2(y - cy, x - cx)) * 4)
                votes.setdefault(k, []).append((g > 150, (r, g, b, 255)))
    flat = {k: sum(v for v, _ in c) * 2 > len(c) for k, c in votes.items()}
    tone = {want: sorted(p for c in votes.values() for v, p in c if v == want) for want in (True, False)}
    yellow, orange = (tone[w][len(tone[w]) // 2] if tone[w] else d for w, d in ((True, yellow), (False, orange)))
    for y in range(im.height):
        for x in range(im.width):
            if hole[x, y]:
                k = int(math.degrees(math.atan2(y - cy, x - cx)) * 4)
                near = min(flat, key=lambda j: abs(j - k))
                px[x, y] = yellow if flat[near] else orange


def burst_centre(im, mask):
    """The point from which every ray keeps one colour."""
    px, hole = im.load(), mask.load()
    pts = [(x, y, px[x, y][1] > 150) for y in range(0, 120, 2) for x in range(0, 320, 2)
           if not hole[x, y] and px[x, y][0] > 190 and px[x, y][2] < 70]

    def mixed(c):
        bins = {}
        for x, y, v in pts:
            bins.setdefault(int(math.degrees(math.atan2(y - c[1], x - c[0]))), []).append(v)
        return sum(min(sum(b), len(b) - sum(b)) for b in bins.values())

    best = min(((x, y) for x in range(130, 195, 5) for y in range(100, 205, 5)), key=mixed)
    return min(((best[0] + i, best[1] + j) for i in range(-4, 5) for j in range(-4, 5)), key=mixed)


def bam():
    """DR04_0: バーン, the gunmen's entrance. The giraffe stays in front of the lettering."""
    im = original("DKGD.BIN/DR04_0.TIM")

    def text(r, g, b):
        green = g > r + 30 and g > b + 20
        blue = b > r + 45 and b > g + 30 and b > 70
        return green or blue

    mask = lettering_mask(im, [(8, 0, 142, 72), (110, 0, 200, 58), (200, 15, 300, 66)], text, 4)
    front = Image.new("L", im.size)
    pen = ImageDraw.Draw(front)
    pen.polygon([(223, 55), (228, 56), (236, 61), (246, 60), (258, 55), (268, 50), (267, 60), (262, 66), (270, 76),
                 (226, 76)], fill=255)  # giraffe's head
    for x0, y0 in ((240, 42), (253, 42)):  # its horns
        pen.ellipse((x0 - 4, y0 - 4, x0 + 4, y0 + 4), fill=255)
        pen.line((x0, y0, x0 + 1, 62), fill=255, width=3)
    mask = ImageChops.multiply(mask, ImageChops.invert(front))
    sunburst(im, mask, burst_centre(im, mask))
    for letter, cx, cy, w, h, angle in (("B", 58, 36, 58, 62, 14), ("A", 122, 32, 60, 62, 6),
                                        ("M", 194, 32, 74, 60, -3), ("!", 262, 36, 34, 62, -9)):
        stamp(im, letter, cx, cy, w, h, angle, (74, 173, 57), (8, 33, 123), 6, cover=front)
    return im


def main():
    (OUT / "logos").mkdir(parents=True, exist_ok=True)
    for name in BLADE:
        blade(name).save(OUT / "logos" / png(name))
    for name, make in (("DKGD.BIN/TIT.TIM", title), ("DKGD.BIN/DR00_0.TIM", pat), ("DKGD.BIN/DR04_0.TIM", bam)):
        make().save(OUT / "logos" / png(name))
    for name, twin in BANNERS.items():
        if list(original(name).getdata()) != list(original(twin).getdata()):
            raise ValueError(f"{name} is not a copy of {twin}")
        Image.open(OUT / "ui" / png(twin)).save(OUT / "logos" / png(name))


if __name__ == "__main__":
    main()
