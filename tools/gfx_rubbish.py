"""Rubbish Blazon trailer: job-ad cards and their pop-in words, testimony captions, please-wait cards, logo, shouts.

    python -X utf8 tools/gfx_rubbish.py    -> gfx/out/rubbish/

LL00-LL05 are the whole cards, LL16-LL20 the cards before their words arrive, LL21-LL34 one word each. All come
from one layout (CARDS), so the words land exactly where the whole card has them.
"""
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from gfx import OUT, ROOT, original, png

S = 4                          # supersampling
WHITE, BLACK = (255, 255, 255), (8, 8, 8)

# card -> (size, baseline, [(word, piece or None)]); each line is centred in 200 px
CARDS = {
    "LL00": [(27, 34, [("Now Hiring:", None)]), (31, 71, [("A", "LL21"), ("Few", "LL22")]),
             (31, 108, [("Heroes", None)])],
    "LL01": [(31, 49, [("Experience:", None)]), (36, 95, [("Not", "LL23"), ("Needed", "LL24")])],
    "LL02": [(27, 34, [("Duties:", None)]), (31, 71, [("Reward", "LL25"), ("Good,", "LL26")]),
             (31, 108, [("Punish", "LL27"), ("Evil", "LL28")])],
    "LL03": [(31, 49, [("Requirement:", None)]), (36, 95, [("Good", "LL29"), ("Looks!", "LL30")])],
    "LL04": [(27, 34, [("Hours:", None)]), (31, 71, [("All Year,", None)]), (31, 108, [("No Days Off", None)])],
    "LL05": [(27, 34, [("Perks:", None)]), (31, 71, [("Girls", "LL31"), ("Will", "LL32")]),
             (31, 108, [("Love", "LL33"), ("You", "LL34")])],
    "LL06": [(34, 52, [("Now in", None)]), (34, 94, [("Production!", None)])],
}
BARE = {"LL00": "LL16", "LL01": "LL17", "LL02": "LL18", "LL03": "LL19", "LL05": "LL20"}

CAPTIONS = {
    "LL07": "~ Chief Thales of Ifley Village Speaks ~",
    "LL08": "~ Testimony of the Mage Stein Endymion ~",
    "LL09": "~ Sister Sylphy Shares Her Story ~",
    "LL10": "~ Mr. Phorkyas, Who Knows Him Well ~",
    "LL11": "~ Chief Thales Speaks Once More ~",
    "LL12": "~ Miss Irisha Milstar, Caught in the Storm ~",
}


def font(name, size):
    return ImageFont.truetype(str(ROOT / f"fonts/{name}.ttf"), round(size))


def name_of(n):
    return f"GRAPH.GRP/{n}.DIV"


def save(n, im):
    im.save(OUT / "rubbish" / png(name_of(n)))


def hard(mask):
    return mask.point(lambda a: 255 if a >= 110 else 0)


def outlined(size, items, face, stroke, fill=WHITE, line=BLACK):
    """items: (text, x, baseline) in picture pixels; letters with a soft edge into the line colour."""
    w, h = size
    masks = []
    for width in (0, round(stroke * S)):
        m = Image.new("L", (w * S, h * S), 0)
        pen = ImageDraw.Draw(m)
        for text, x, y in items:
            pen.text((x * S, y * S), text, font=face, fill=255, anchor="ls", stroke_width=width, stroke_fill=255)
        masks.append(m.resize(size, Image.BOX))
    out = Image.composite(Image.new("RGB", size, fill), Image.new("RGB", size, line), masks[0]).convert("RGBA")
    out.putalpha(hard(masks[1]))
    return out


def cards():
    for card, lines in CARDS.items():
        whole, bare = (Image.new("RGBA", (200, 120)) for _ in range(2))
        for size, base, words in lines:
            face = font("Anton-Regular", size * S)
            space = face.getlength(" ") / S * 1.8
            widths = [face.getlength(word) / S for word, _ in words]
            x = (200 - sum(widths) - space * (len(words) - 1)) / 2
            for (word, piece), width in zip(words, widths):
                art = outlined((200, 120), [(word, x, base)], face, 1.4)
                whole.alpha_composite(art)
                if piece:
                    save(piece, art)
                else:
                    bare.alpha_composite(art)
                x += width + space
        save(card, whole)
        if card in BARE:
            save(BARE[card], bare)


def captions():
    face = font("LiberationSerif-Bold", 16 * S)
    for n, text in CAPTIONS.items():
        width = face.getlength(text) / S
        wide = max(256, math.ceil(width) + 6)
        art = outlined((wide, 32), [(text, (wide - width) / 2, 21)], face, 1.0)
        if wide > 256:                                  # condense the long ones to the strip
            art = art.resize((256, 32), Image.BOX)
            art.putalpha(hard(art.getchannel("A")))
        save(n, art)


def wait_cards():
    # vertical brush column on blossom art: take the ink out and let the surroundings close over it
    im = original(name_of("LL13")).convert("RGB")
    box = (136, 22, 180, 236)
    crop = im.crop(box)
    # ink and its soft grey edge; the blossoms behind are pink, not grey
    r, g, b = crop.split()
    tint = ImageChops.subtract(ImageChops.lighter(ImageChops.lighter(r, g), b),
                               ImageChops.darker(ImageChops.darker(r, g), b))
    lum = crop.convert("L")
    grey = ImageChops.multiply(tint.point(lambda v: 255 if v < 7 else 0), lum.point(lambda v: 255 if v < 253 else 0))
    ink = ImageChops.lighter(lum.point(lambda v: 255 if v < 150 else 0), grey).filter(ImageFilter.MaxFilter(5))
    px, m = crop.load(), ink.load()
    todo = [(x, y) for y in range(crop.height) for x in range(crop.width) if m[x, y]]
    for y in range(crop.height):                        # start from the clean pixels left and right
        clean = [x for x in range(crop.width) if not m[x, y]]
        for x in range(crop.width):
            if m[x, y]:
                a = max((c for c in clean if c < x), default=clean[0])
                b = min((c for c in clean if c > x), default=clean[-1])
                t = (x - a) / (b - a) if b != a else 0
                px[x, y] = tuple(round(p + (q - p) * t) for p, q in zip(px[a, y], px[b, y]))
    for _ in range(12):
        for x, y in todo:
            near = [px[i, j] for i, j in ((x-1, y), (x+1, y), (x, y-1), (x, y+1))
                    if 0 <= i < crop.width and 0 <= j < crop.height]
            px[x, y] = tuple(sum(c) // len(near) for c in zip(*near))
    for y in range(crop.height):                        # inside the white oval there is nothing to reconstruct
        if min(sum(px[0, y]), sum(px[crop.width - 1, y])) >= 3 * 254:
            for x in range(crop.width):
                px[x, y] = (255, 255, 255)
    im.paste(crop, box)
    face = font("LiberationSerif-Bold", 30 * S)
    mask = Image.new("L", (320 * S, 240 * S), 0)
    pen = ImageDraw.Draw(mask)
    for text, y in (("Please wait", 106), ("a moment.", 142)):
        pen.text((142 * S, y * S), text, font=face, fill=255, anchor="ms")
    im.paste((8, 8, 8), (0, 0), mask.resize((320, 240), Image.LANCZOS))
    save("LL13", im.convert("RGBA"))

    im = original(name_of("LL13改")).convert("RGB")
    teal = im.getpixel((5, 5))
    for box in ((40, 45, 312, 92), (90, 84, 312, 132)):
        im.paste(teal, box)
    mask = Image.new("L", (320 * S, 240 * S), 0)
    pen = ImageDraw.Draw(mask)
    face = font("LilitaOne-Regular", 36 * S)
    for text, x, y in (("One Moment,", 54, 83), ("Please", 164, 122)):
        pen.text((x * S, y * S), text, font=face, fill=255, anchor="ls")
    im.paste((231, 231, 231), (0, 0), mask.resize((320, 240), Image.LANCZOS))
    save("LL13改", im.convert("RGBA"))


def logo(n, clear, box, depth):
    """Teal slanted title with a cream edge above left and a brown shadow below right, on the yellow plate."""
    im = original(name_of(n))
    for rect in clear:
        im.paste((255, 206, 0, 255), rect)
    face = font("Anton-Regular", 200)
    text = "Rubbish Blazon"
    l, t, r, b = face.getbbox(text)
    flat = Image.new("L", (r - l, b - t), 0)
    ImageDraw.Draw(flat).text((-l, -t), text, font=face, fill=255)
    lean = 0.28
    slant = flat.transform((flat.width + round(lean * flat.height), flat.height), Image.AFFINE,
                           (1, lean, -lean * flat.height, 0, 1, 0), Image.BICUBIC)
    slant = slant.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
    for colour, shift, blur in (((156, 115, 41), depth, depth / 3), ((255, 231, 189), -depth, depth / 4),
                                ((0, 90, 111), 0, 0)):
        layer = Image.new("L", im.size, 0)
        layer.paste(slant, (box[0] + shift, box[1] + shift))
        if blur:
            layer = layer.filter(ImageFilter.GaussianBlur(blur))
            layer = layer.point(lambda a: min(255, a * 3 // 2))
        im.paste(colour + (255,), (0, 0), layer)
    save(n, im)


def shout(n, lines):
    """White brush shout on transparency. lines: (text, size, centre x, centre y, degrees)."""
    out = Image.new("L", (256 * S, 128 * S), 0)
    for text, size, cx, cy, turn in lines:
        face = font("Knewave-Regular", size * S)
        l, t, r, b = face.getbbox(text)
        word = Image.new("L", (r - l, b - t), 0)
        ImageDraw.Draw(word).text((-l, -t), text, font=face, fill=255)
        word = word.rotate(turn, Image.BICUBIC, expand=True)
        out.paste(255, (cx * S - word.width // 2, cy * S - word.height // 2), word)
    im = Image.new("RGBA", (256, 128), WHITE + (0,))
    im.putalpha(hard(out.resize((256, 128), Image.BOX)))
    save(n, im)


def scream():
    """The orange dotted shriek, each letter trailing a beam to one point below."""
    size = (320, 256)
    big = (size[0] * S, size[1] * S)
    vx, vy = 160, 251
    letters = [("G", 64, 36, 78, 20), ("Y", 62, 77, 68, 13), ("A", 76, 119, 70, 6), ("A", 84, 165, 72, 0),
               ("A", 76, 210, 70, -7), ("H", 72, 249, 62, -13), ("!", 84, 281, 64, -18), ("!", 78, 299, 74, -23)]
    masks = []
    for text, pt, cx, cy, turn in letters:
        face = font("LilitaOne-Regular", pt * S)
        l, t, r, b = face.getbbox(text)
        glyph = Image.new("L", (r - l, b - t), 0)
        ImageDraw.Draw(glyph).text((-l, -t), text, font=face, fill=255)
        glyph = glyph.rotate(turn, Image.BICUBIC, expand=True)
        m = Image.new("L", big, 0)
        m.paste(glyph, (cx * S - glyph.width // 2, cy * S - glyph.height // 2), glyph)
        masks.append((m, cx, cy))

    out = Image.new("RGBA", size)

    def stamp(mask, colour):
        small = hard(mask.resize(size, Image.BOX))
        out.paste(colour + (255,), (0, 0), small)

    for m, cx, cy in sorted(masks, key=lambda v: -abs(v[1] - vx)):
        # the beam: the letter's lower outline joined to the vanishing point
        small = hard(m.resize(size, Image.BOX))
        x0, y0, x1, y1 = small.getbbox()
        half, low = (x1 - x0) / 2, y0 + (y1 - y0) * 0.6
        mid = (x0 + x1) / 2
        for colour, spread in (((115, 99, 49), 0.95), ((222, 165, 107), 0.55)):
            beam = Image.new("L", big, 0)
            ImageDraw.Draw(beam).polygon([((mid - half * spread) * S, low * S), ((mid + half * spread) * S, low * S),
                                          (vx * S, vy * S)], fill=255)
            stamp(beam, colour)
    for m, cx, cy in masks:
        face_mask = hard(m.resize(size, Image.BOX))
        rim = face_mask.filter(ImageFilter.MaxFilter(7))
        out.paste((156, 90, 16, 255), (0, 0), rim)
        out.paste((255, 156, 33, 255), (0, 0), face_mask)
        dots = Image.new("L", size, 0)
        pen = ImageDraw.Draw(dots)
        for y in range(4, 140, 9):
            for x in range(3 + (y // 9 % 2) * 5, 320, 11):
                pen.rectangle((x, y, x + 1, y + 1), fill=255)
        inner = face_mask.filter(ImageFilter.MinFilter(5))
        out.paste((156, 90, 16, 255), (0, 0), ImageChops.multiply(dots, inner))
    save("LL_44", out)


def boast():
    """Pink handwriting along the original's sagging curve; the red hearts stay."""
    n = "LL_45_00"
    im = original(name_of(n))
    pink = (255, 140, 222)
    clean = [(0, 0, 0, 0) if c[:3] != (222, 0, 41) else c for c in im.getdata()]
    im.putdata(clean)
    face = font("PatrickHand-Regular", 34 * S)
    stroke = round(0.8 * S)
    text = "Girls just love me~!"
    total = face.getlength(text) / S
    left = (320 - total) / 2

    def curve(x):
        return 93 - 40 * ((x - 150) / 140) ** 2

    mask = Image.new("L", (320 * S, 128 * S), 0)
    x = left
    for ch in text:
        step = face.getlength(ch) / S
        mid = x + step / 2
        slope = (curve(mid + 1) - curve(mid - 1)) / 2
        tile = Image.new("L", (60 * S, 60 * S), 0)
        ImageDraw.Draw(tile).text((30 * S, 40 * S), ch, font=face, fill=255, anchor="ms",
                                  stroke_width=stroke, stroke_fill=255)
        tile = tile.rotate(-math.degrees(math.atan(slope)), Image.BICUBIC, center=(30 * S, 30 * S))
        at = (round((mid - 30) * S), round((curve(mid) - 30) * S))
        mask.paste(255, at, tile)
        x += step
    im.paste(pink + (255,), (0, 0), hard(mask.resize((320, 128), Image.BOX)))
    save(n, im)


def main():
    (OUT / "rubbish").mkdir(parents=True, exist_ok=True)
    cards()
    captions()
    wait_cards()
    logo("LL14", [(55, 113, 266, 148)], (66, 118, 254, 143), 1)
    # the plate's gloss reaches down the left end to y 92: the upper rows are cleared from further in
    logo("LL15", [(60, 85, 612, 89), (44, 89, 612, 93), (28, 93, 612, 186)], (50, 100, 590, 172), 4)
    shout("LL_41", [("Chief!!", 70, 128, 66, 4)])
    shout("LL_42", [("Aaaal!!", 72, 126, 62, 5)])
    shout("LL_43", [("What a", 44, 108, 38, 4), ("Physique!", 50, 132, 89, 4)])
    scream()
    boast()


if __name__ == "__main__":
    main()
