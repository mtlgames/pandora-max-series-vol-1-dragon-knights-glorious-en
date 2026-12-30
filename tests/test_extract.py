"""Text extraction regression tests. Only the full corpus test requires the local dump."""
from pathlib import Path
import struct
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from dkg_text import GAME, script_records  # noqa: E402
from extract import HEADER, check_lines, verify  # noqa: E402
from debug.strview import extract_script_jp_strings  # noqa: E402
from pandora import decompress  # noqa: E402


def fixture_script(extra=b""):
    # Two unaligned references beyond the original viewer's label+0x100 scan.
    code = bytearray(0x140)
    title = "……".encode("cp932")
    message = bytes.fromhex("020f00 021b00 051a00008000 8140 2121 213f 4c4c 5252 5f5f 0106")
    code[0x120:0x12a] = bytes.fromhex("0b08000009 03") + struct.pack("<I", len(code))
    code[0x12b:0x135] = bytes.fromhex("0308000009 03") + struct.pack("<I", len(code)+8+len(extra))
    code += title + bytes(4) + extra + message + bytes(4)
    code += bytes(-len(code) % 4)
    struct.pack_into("<I", code, 0, len(code))
    return bytes(code) + struct.pack("<25s3sII", b"start", b"\x02\0\x01", 16, 0)


def test_punctuation_custom_glyphs_and_embedded_nuls():
    buf = fixture_script()
    first, second = script_records(buf)
    assert first.jp == "……"
    assert first.refs == (0x126,) and second.refs == (0x131,)
    assert second.jp == "{spacing:00}{given:00}{xy16:00008000}　!!!?LLRR__{wait}"
    assert GAME.encode(second.jp) == second.raw
    assert extract_script_jp_strings(buf) == [("000140", first.raw), ("000148", second.raw)]


def test_unexplained_gap_is_an_error():
    with pytest.raises(ValueError, match="gap"):
        list(script_records(fixture_script(b"junk")))


def test_lzss_overlap():
    # Literal 'A', short backreference -1 length 4 (bits 0 10 10).
    assert decompress(struct.pack("<II4B", 5, 0x50000000, 65, 255, 0, 0)) == b"AAAAA"


def test_tsv_preserves_original_and_allows_translation(tmp_path):
    path = tmp_path / "sample.tsv"
    expected = [HEADER, "id\trender\t000011\t\t　あ　\t\t6"]
    path.write_text(HEADER + "\nid\trender\t000011\t\t　あ　\t English \t6\n", encoding="utf8")
    check_lines(path, expected)
    path.write_text(HEADER + "\nid\trender\t000011\t\tあ\t English \t6\n", encoding="utf8")
    with pytest.raises(ValueError, match="original differs"):
        check_lines(path, expected)


@pytest.mark.skipif(not (ROOT / "rom").exists(), reason="no dump here")
def test_original_roundtrip_and_coverage():
    verify()
