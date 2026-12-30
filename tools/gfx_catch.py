"""Redraws the Catch! trailer pictures (group catch) into gfx/out/catch/.

    python -X utf8 tools/gfx_catch.py
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from gfx import OUT, ROOT, original, png

CAPTION = "LiberationSansNarrow-Bold"
WHITE, RED, BLACK = (255, 255, 255), (255, 0, 0), (8, 8, 8)


def font(name, size):
    return ImageFont.truetype(str(ROOT / f"fonts/{name}.ttf"), size)


def load(name):
    return original(f"DKGD.BIN/{name}.TIM")


def save(name, im):
    path = OUT / "catch" / png(f"DKGD.BIN/{name}.TIM")
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def hard(im):
    im.putalpha(im.getchannel("A").point(lambda a: 255 if a >= 110 else 0))
    return im


def caption(im, parts, centre_y, size=34, width=308):
    """One outlined line, parts = [(text, colour)], condensed into width and centred."""
    f = font(CAPTION, size)
    art = Image.new("RGBA", (int(sum(f.getlength(s) for s, _ in parts)) + 4, size + 14))
    pen, x = ImageDraw.Draw(art), 2
    for s, colour in parts:
        pen.text((x, 3), s, font=f, fill=colour, stroke_width=1, stroke_fill=BLACK)
        x += f.getlength(s)
    box = art.getbbox()
    art = art.crop((box[0], 0, box[2], art.height))
    if art.width > width:
        if width / art.width < 0.6:
            raise ValueError(f"{parts}: too long ({art.width})")
        art = art.resize((width, art.height), Image.LANCZOS)
    # centre on the letters' cap height, not on descenders
    cap = f.getbbox("H")
    top = round(centre_y - 3 - (cap[1] + cap[3]) / 2)
    im.alpha_composite(art, ((im.width - art.width) // 2, top))


def captions():
    white = lambda s: [(s, WHITE)]
    slides = {
        "CYOKOKUA": (36, [(white("L...Luckyyyy!!"), 60)]),
        "CYOKOKUB": (32, [(white("Or so I thought, for about a second..."), 60)]),
        "CYOKOKUC": (32, [(white("What is up with this school!?"), 47),
                          ([("My rosy school life with ", WHITE), ("Ayuri", RED)], 120),
                          (white("What's gonna happen to it!?"), 191)]),
        "CYOKOKUD": (32, [(white("Girls chasing me is great and all,"), 33),
                          (white("but why do I have to fight them!?"), 87)]),
        "CYOKOKUE": (32, [(white("...Maybe women are just my curse..."), 57)]),
        "CYOKOKUF": (29, [(white("Characters designed by hit manga artist"), 53),
                          (white("Takahiro Seguchi,"), 100),
                          (white("the series' strongest romantic comedy"), 148),
                          (white("makes its long-awaited debut!"), 198)]),
        "CYOKOKUG": (36, [(white("Urk!!"), None)]),
    }
    for name, (size, lines) in slides.items():
        source = load(name)
        im = Image.new("RGBA", source.size)
        box = source.getbbox()
        for parts, y in lines:
            caption(im, parts, y if y is not None else (box[1] + box[3]) / 2, size)
        save(name, hard(im))


def soon_frame(source, frame):
    """'Coming Soon' in bouncing rounded letters; the original heart stays."""
    im = Image.new("RGBA", (112, 24))
    im.paste(source.crop((94, 0, 112, 24)), (94, 0))
    f = font("PatrickHand-Regular", 17)
    text = "Coming Soon"
    x = 93 - sum(f.getlength(c) + 0.5 for c in text)
    if x < 1:
        raise ValueError("Coming Soon does not fit")
    top = 12 - (f.getbbox("C")[1] + f.getbbox("g", anchor="la")[3]) / 2  # capitals to descender, centred
    pen = ImageDraw.Draw(im)
    for i, c in enumerate(text):
        dy = ((i + frame) % 3 == 0) - ((i + frame) % 3 == 1)
        pen.text((x, round(top) + dy), c, font=f, fill=WHITE, stroke_width=1, stroke_fill=(115, 115, 115))
        x += f.getlength(c) + 0.5
    return hard(im)


def coming_soon():
    save("CYOKOKU1", soon_frame(load("CYOKOKU1"), 0))
    strip = load("CYOKOKUH")
    im = Image.new("RGBA", strip.size)
    for frame in range(3):
        im.paste(soon_frame(strip.crop((0, 24 * frame, 112, 24 * frame + 24)), frame), (0, 24 * frame))
    save("CYOKOKUH", im)


def logo():
    """The Catch! logo stays; only the Japanese subtitle under it is redrawn."""
    im = load("CATCH")
    a = np.array(im)
    r, b = a[..., 0].astype(int), a[..., 2].astype(int)
    old = (b > 200) & (r < 225)
    old[:50] = False
    old[:, 232:] = False
    a[old] = 255
    im = Image.fromarray(a)
    f = font("LilitaOne-Regular", 18)
    text = "~Kimochi Sensation~"
    x = (256 - 6 - f.getlength(text)) / 2
    heights = [68, 63, 61, 60, 59, 59, 60, 61, 61, 60, 62, 63, 65, 66, 67, 67, 65, 63, 60]
    pen = ImageDraw.Draw(im)
    for c, y in zip(text, heights):
        pen.text((x, y), c, font=f, fill=(99, 255, 255), stroke_width=1, stroke_fill=(90, 150, 255))
        x += f.getlength(c)
    save("CATCH", im)


def board():
    """The sign over the pass list, drawn in the sign's own slant."""
    im = load("LO000").convert("RGB")
    a = np.array(im)
    quad = [(32, 36), (141, 7), (141, 29), (32, 53)]
    mask = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(mask, [np.array(quad, np.int32)], 1)
    ink = (a.max(axis=2) < 175).astype(np.uint8)
    ink = cv2.dilate(ink, np.ones((3, 3), np.uint8)) & mask
    a = cv2.inpaint(a, ink, 4, cv2.INPAINT_TELEA)
    f = font(CAPTION, 56)
    text = "Shimeiin Academy Admits"
    box = f.getbbox(text)
    flat = Image.new("L", (box[2] - box[0], box[3] - box[1]))
    ImageDraw.Draw(flat).text((-box[0], -box[1]), text, font=f, fill=255)
    h, w = flat.height, flat.width
    target = np.float32([(34, 37), (139, 11), (139, 27), (34, 51)])
    warp = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), target * 4)
    big = cv2.warpPerspective(np.array(flat), warp, (im.width * 4, im.height * 4))
    alpha = cv2.resize(big, (im.width, im.height), interpolation=cv2.INTER_AREA).astype(float)[..., None] / 255
    alpha = np.clip(alpha * 1.25, 0, 1)
    a = (a * (1 - alpha) + np.array((24, 16, 16)) * alpha).round().astype(np.uint8)
    save("LO000", Image.fromarray(a).convert("RGBA"))


captions()
coming_soon()
logo()
board()
