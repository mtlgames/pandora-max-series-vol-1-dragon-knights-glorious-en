"""Dragon Knights Glorious archive and executable readers (docs/re/archives.md, compression.md)."""
from struct import unpack_from


def u32(data, pos):
    return unpack_from("<I", data, pos)[0]


def members(data):
    """Yield name and payload in directory order, including duplicate names."""
    pck = data.startswith(b"DATALINKER_V1.00")
    start = 20 if pck else 8
    for i in range(u32(data, start - 4)):
        name, size, offset = unpack_from("<III" if pck else "<H2xII", data, start + 12*i)
        if offset + size > len(data):
            raise ValueError(f"member {i} extends past EOF")
        yield data[name:data.index(0, name)].decode("cp932"), data[offset:offset+size]


def decompress(data):
    """Pandora LZSS. Three independent readers share a single word cursor."""
    size = u32(data, 0)
    pos = 4

    def reader(width):
        nonlocal pos
        while True:
            word = u32(data, pos)
            pos += 4
            shifts = range(31, -1, -1) if width == 1 else range(0, 32, width)
            for shift in shifts:
                yield (word >> shift) & ((1 << width) - 1)

    bits, literals, halves = map(reader, (1, 8, 16))
    out = bytearray()
    while len(out) < size:
        if not next(bits):
            out.append(next(literals))
            continue
        if next(bits):
            h = next(halves)
            distance, length, limit = 8192 - (h & 8191), 3 + (h >> 13), 10
        else:
            distance = 256 - next(literals)
            length, limit = 2 + next(bits)*2 + next(bits), 5
        if length == limit:
            n = 0
            while next(bits):
                n += 1
            if n:
                extra = 0
                for _ in range(n):
                    extra = 2*extra + next(bits)
                length += 1 + extra
        for _ in range(length):
            out.append(out[-distance])
    if len(out) != size:
        raise ValueError("match overruns output")
    return bytes(out)


def executable(data):
    """Return the unpacked body with file offset 0 mapping to RAM 0x80010000."""
    raw = decompress(data[0x800:0x37cd8])
    if len(raw) != 0x74008 or unpack_from("<II", raw) != (0x80010000, 0x800183b8):
        raise ValueError("unexpected PS-X EXE layout")
    return raw[8:]
