"""Unit tests for tools/debug/save.py (PS1 memory card save editor)."""
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/debug"))
import save  # noqa: E402


def make_synthetic_mcd() -> bytearray:
    mcd = bytearray(save.MCD_SIZE)
    # Directory slot 1 header
    fr = bytearray(save.FRAME_SIZE)
    fr[0] = 0x51
    struct.pack_into("<I", fr, 4, save.BLOCK_SIZE)
    name = b"BISLPS-02391-950DKG0"
    fr[10:10 + len(name)] = name
    fr[127] = save.frame_xor(fr)
    mcd[save.FRAME_SIZE:2 * save.FRAME_SIZE] = fr
    # Block 1 payload
    blk = save.BLOCK_SIZE
    mcd[blk:blk + 4] = b"SC\x13\x01"
    mcd[blk + 0x200:blk + 0x210] = save.MAGIC
    struct.pack_into("<II", mcd, blk + 0x210, 0x30474B44, 0x75C)
    struct.pack_into("<I", mcd, blk + 0x218, 0xA21)
    return mcd


def test_edit_fields_and_checksum(tmp_path):
    src = tmp_path / "base.mcd"
    out = tmp_path / "edited.mcd"
    src.write_bytes(make_synthetic_mcd())

    rc = save.main([
        str(src), "-o", str(out),
        "--chapter", "3", "--gold", "123456", "--level", "42",
        "--party", "0,2,3,5", "--all-items", "7",
        "--unlock-omake", "--playtime", "3661",
        "--dyke-name", "ダイク",
    ])
    assert rc == 0

    mcd = bytearray(out.read_bytes())
    slot = save.find_save_slot(mcd)
    assert slot == 1
    fr = mcd[slot * 128:(slot + 1) * 128]
    assert fr[127] == save.frame_xor(fr)

    blk_off, data_off, _ = save.locate_data(mcd, slot)
    assert struct.unpack_from("<HH", mcd, data_off + save.OFF_TITLE_IDX) == (32, 158)
    assert struct.unpack_from("<i", mcd, data_off + save.OFF_LABEL_IDX)[0] == 8
    assert struct.unpack_from("<i", mcd, data_off + save.OFF_GOLD)[0] == 123456
    assert struct.unpack_from("<i", mcd, data_off + save.OFF_PLAYTIME)[0] == 3661 * 60
    assert list(struct.unpack_from("<4b", mcd, data_off + save.OFF_PARTY)) == [0, 2, 3, 5]
    assert mcd[data_off + save.CHAR_BASES["dyke"]] == 42
    assert struct.unpack_from("<HB", mcd, data_off + save.OFF_ITEMS + 0) == (1, 7)
    assert struct.unpack_from("<HB", mcd, data_off + save.OFF_ITEMS + 139 * 3) == (140, 7)
    # Omake endings (25 bits) all set
    endings = sum(1 for b in range(0x2BC, 0x2D5) if (mcd[data_off + save.OFF_FLAGS + (b >> 3)] >> (b & 7)) & 1)
    assert endings == 25
    # SC header playtime updated to ００１：０１：０１
    sc_time = bytes(mcd[blk_off + 0x32:blk_off + 0x32 + 18]).decode("cp932")
    assert sc_time == "００１：０１：０１"
    # Dyke name stored
    dyke = bytes(mcd[data_off + save.NAME_OFFSETS["dyke"]:data_off + save.NAME_OFFSETS["dyke"] + 36]).split(b"\x00", 1)[0]
    assert dyke.decode("cp932") == "ダイク"


def test_bad_size_rejected(tmp_path):
    bad = tmp_path / "bad.mcd"
    bad.write_bytes(b"short")
    with pytest.raises(SystemExit):
        save.main([str(bad), "--info"])
