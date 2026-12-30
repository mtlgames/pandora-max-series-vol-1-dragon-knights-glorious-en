"""Original 5-column Latin pixel alphabet for the game's proportional 2bpp blitter."""
from struct import pack

from pandora import u32

# Columns from left to right, bit 0 at top. Lowercase descenders use bit 7.
ALPHABET = """
00 5f 070007 147f147f14 242a7f2a12 2313086462 3649552250 07
1c2241 41221c 14083e0814 08083e0808 a060 08080808 6060 6010080403
3e5149453e 427f40 6251494946 2241494936 1814127f10 2745454539 3c4a494930 0101710907
3649494936 064949291e 3636 a666 08142241 14141414 41221408 0201510906
3e415d555e 7e0909097e 7f49494936 3e41414122 7f4141221c 7f494941 7f090901 3e4149497a
7f0808087f 417f41 2040413f 7f08142241 7f404040 7f020c027f 7f0408107f 3e4141413e
7f09090906 3e4151215e 7f09192946 2649494932 01017f0101 3f4040403f 1f2040201f 7f2018207f
6314081463 0304780403 6151494543 7f4141 0304081060 41417f 0402010204 4040404040
0102 20545478 7f444438 384444 3844447f 38545458 087e0901 18a4a47c
7f040478 447d40 80447d 7f102844 417f40 7c04780478 7c040478 38444438
fc242418 182424fc 7c080404 48545424 043f4440 3c40407c 1c2040201c 7c4030407c
4428102844 1ca0a07c 64544c 083641 7f 413608 0804081008
""".split()
PRINTABLE = "".join(map(chr, range(32, 127)))


def glyph(char, fixed=0):
    columns = bytes.fromhex(ALPHABET[ord(char)-32])
    width = fixed or len(columns)+2
    x0 = (width-len(columns))//2
    fill = {(x+x0, y+2) for x, col in enumerate(columns)
            for y, bit in enumerate((0, 0, 1, 2, 2, 3, 4, 4, 5, 6, 6, 7, 7)) if col >> bit & 1}
    pixels = {(x+dx, y+dy): 1 for x, y in fill for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    pixels.update(dict.fromkeys(fill, 3))
    bits = sum(value << (2*(y*width+x)) for (x, y), value in pixels.items())
    return width, width, bits.to_bytes(width*4, "little")


LATIN = {c: glyph(c) for c in PRINTABLE}


def width(text, spacing=1):
    """Pixel extent, excluding the advance after the final glyph."""
    return sum(LATIN[c][1] for c in text) + max(0, len(text)-1)*spacing


def read_font(data):
    result = {}
    i = 0
    while data[i]:
        trail = u32(data, i) >> 8
        start = u32(data, i+4)
        while data[trail]:
            key, w, advance, h = data[trail:trail+4]
            assert h == 15
            end = start + w*4
            result[data[i], key] = w, advance, data[start:end]
            start, trail = end, trail+4
        i += 8
    return result


def write_font(chars):
    leads = {}
    for (lead, trail), (w, advance, pixels) in sorted(chars.items()):
        table, bits = leads.setdefault(lead, (bytearray(), bytearray()))
        table.extend((trail, w, advance, 15))
        bits.extend(pixels)
    head, subs, data = bytearray(), bytearray(), bytearray()
    first = (len(leads)+1)*8
    base = first + 4*(len(chars)+len(leads))
    for lead, (table, bits) in leads.items():
        head.extend(pack("<II", lead | (first+len(subs)) << 8, base+len(data)))
        subs.extend(table + bytes(4))
        data.extend(bits)
    return bytes(head + bytes(8) + subs + data)


def english_font(data, fixed=0):
    """Keep the allocation, symbols, numbers, kana and as many kanji as fit."""
    chars = read_font(data)
    if fixed == 9:
        # Built-in slot -1. Keep every symbol and the fullwidth numeric formatter.
        chars = {k: v for k, v in chars.items() if k < (0x82, 0x60)}
    assert len(ALPHABET) == 95
    latin = {(0x80, ord(c)): glyph(c, fixed) for c in PRINTABLE}
    occupied = len(write_font(chars)) + 12 + sum(4+4*w for w, _, _ in latin.values())
    for key in sorted(chars, reverse=True):
        if occupied <= len(data):
            break
        occupied -= 4 + 4*chars.pop(key)[0]
    chars.update(latin)
    out = write_font(chars)
    assert len(out) <= len(data) and read_font(out) == chars
    return out.ljust(len(data), b"\0")
