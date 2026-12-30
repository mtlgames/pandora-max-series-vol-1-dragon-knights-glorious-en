"""Marker disc building blocks, independent of the local CD image and emulator."""
from pathlib import Path
import random
import struct
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from english_font import LATIN, PRINTABLE, glyph, read_font, width, write_font  # noqa: E402
from marker import archive, compact  # noqa: E402
from marker_check import exact  # noqa: E402
from marker_layout import operand, visible, vm_box  # noqa: E402
from pandora import compress, decompress  # noqa: E402


def test_lzss_stream_order_distances_and_extensions():
    r = random.Random(23)
    for n in [0, 1, 2, 4, 5, 6, 9, 10, 11, 12, 31, 32, 256, 257, 8192, 8193]:
        x = r.randbytes(n)
        raw = x + x + b"#"*n + x[:37]
        assert decompress(compress(raw)) == raw


def test_latin_metrics_and_roundtrip():
    assert len(LATIN) == 95 and width("iii") < width("WWW")
    assert width("  ") == 7
    for fixed in (0, 9, 15):
        chars = {(128, ord(c)): glyph(c, fixed) for c in PRINTABLE}
        assert read_font(write_font(chars)) == chars
        for (_, value), (w, advance, pixels) in chars.items():
            assert w == advance and len(pixels) == w*4
            assert any(pixels) == (value != 32)
    for n in range(15, 305):
        assert width(exact(n)) == n


def test_marker_codes_and_projection():
    assert len({compact(i) for i in range(11566)}) == 11566
    assert visible("{color:03}{given:00}{nl}{number:03}") == r"WWWWWWWW\n999"
    assert visible("{xy16:00010A00}HP{decimal:22}") == r"\nHP99"
    arg = bytes.fromhex("0108080807ffe10100090908 01d000 0b006e 09")
    assert operand(arg, len(arg), 1) == 98
    assert operand(arg, len(arg), 2) is None
    choice = arg + bytes.fromhex("13030800000903")
    assert vm_box("test", choice, {len(arg): "DSP_TSW3"}, len(choice)) == ("framed_choice", 66)
    assert vm_box("test", choice, {len(arg): "DSP_TSWTS2"}, len(choice)) == ("bag", None)


def test_archive_updates_only_slot_and_checks_capacity():
    data = struct.pack("<IIIII", 24, 1, 20, 3, 24) + b"abc\0old!"
    assert archive(data, lambda k, v: k.encode()) == data[:24]+b"ABC!"
    with pytest.raises(ValueError, match="allocation"):
        archive(data, lambda k, v: b"overflow")
