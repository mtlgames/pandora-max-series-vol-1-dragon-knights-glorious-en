"""Dragon Knights Glorious archive and executable readers (docs/re/archives.md, compression.md)."""
from struct import pack, unpack_from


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


def compress(data):
    """Pandora LZSS. Reserve a word at the first read from each interleaved stream."""
    words = [len(data)]

    def writer(width):
        slot = left = 0

        def put(value):
            nonlocal slot, left
            if not left:
                slot, left = len(words), 32
                words.append(0)
            left -= width
            words[slot] |= value << (left if width == 1 else 32-width-left)
        return put

    bit, byte, half = map(writer, (1, 8, 16))
    # Reverse chains on pairs, including positions inside a previous copy.
    prev = []
    heads = {}
    for p in range(len(data)):
        key = data[p:p+2]
        prev.append(heads.get(key, -8193))
        heads[key] = p

    def match(p):
        length, dist = 1, 0
        q = prev[p]
        while p-q <= 8192 and length < len(data)-p:
            if length == 1 and p-q > 256:
                length = 2
            if p+length >= len(data):
                break
            if data[p+length] == data[q+length] and data[p:p+length] == data[q:q+length]:
                length += 1
                while p+length < len(data) and data[p+length] == data[q+length]:
                    length += 1
                dist = p-q
            q = prev[q]
        return (length, dist) if dist else (1, 0)

    p = 0
    while p < len(data):
        length, dist = match(p)
        if dist and p+length < len(data) and match(p+1)[0] > length+1:
            length, dist = 1, 0
        if not dist:
            bit(0)
            byte(data[p])
        else:
            bit(1)
            if dist <= 256:
                bit(0)
                byte(256-dist)
                limit = 5
                code = min(length, limit)-2
                bit(code >> 1)
                bit(code & 1)
            else:
                bit(1)
                limit = 10
                half((min(length, limit)-3) << 13 | (8192-dist))
            if length >= limit:
                value = length-limit-1
                n = max(1, value.bit_length()) if value >= 0 else 0
                for _ in range(n):
                    bit(1)
                bit(0)
                for i in reversed(range(n)):
                    bit((value >> i) & 1)
        p += length
    return pack(f"<{len(words)}I", *words)
