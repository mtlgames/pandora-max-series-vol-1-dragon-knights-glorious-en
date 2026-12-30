"""String viewer driver for Dragon Knights Glorious (SLPS-02391).

Extracts raw strings from a SYSD.GRP compiled script (or a TSV of id<TAB>hex) into a queue file,
runs tools/debug/strview.lua in PCSX-Redux, and builds a contact sheet of every rendered page.

    python -X utf8 tools/debug/strview.py --rom build/dkg_en.cue --script 01_00.DAT --start 0 --count 10 --out work/qa/strview_test
    python -X utf8 tools/debug/strview.py --rom build/dkg_en.cue --queue my_strings.tsv --out work/qa/strview_custom
"""
import argparse
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402


def read_grp_entry(grp_path: Path, name: str) -> bytes:
    data = grp_path.read_bytes()
    _, count = struct.unpack_from("<II", data, 0)
    target = name.upper()
    for i in range(count):
        name_off, _, size, off = struct.unpack_from("<HHII", data, 8 + i * 12)
        end = data.index(b"\x00", name_off)
        fname = data[name_off:end].decode("cp932", errors="replace")
        if fname.upper() == target:
            return data[off:off + size]
    raise KeyError(f"{name} not found in {grp_path}")


def extract_script_jp_strings(buf: bytes) -> list[tuple[str, bytes]]:
    """Return [(hex_off, raw_bytes), ...] for Japanese/dialogue strings in a compiled .DAT/.WDT script."""
    lbl_off = struct.unpack_from("<I", buf, 0)[0]
    # All bytecode sits before the string pool; max label code offset is a safe lower bound for pool_start
    max_code = 0x10
    pos = lbl_off
    while pos + 4 <= len(buf) and struct.unpack_from("<I", buf, pos)[0] != 0:
        max_code = max(max_code, struct.unpack_from("<I", buf, pos + 28)[0])
        pos += 32
    seen = set()
    hits = []
    # Scan bytecode for 0x03 <u32 offset> string-pool references pointing into [max_code, lbl_off)
    for i in range(0x10, min(lbl_off, max_code + 0x100)):
        if buf[i] == 3 and i + 5 <= lbl_off:
            off = struct.unpack_from("<I", buf, i + 1)[0]
            if off in seen or off <= max_code or off >= lbl_off:
                continue
            if off > 0 and buf[off - 1] != 0:
                continue
            end = buf.find(b"\x00", off)
            if end <= off or end > lbl_off:
                continue
            raw = buf[off:end]
            # Keep strings containing Shift-JIS lead bytes (>= 0x81) and not a disc file path
            if any(b >= 0x81 for b in raw) and not raw.startswith(b"\\"):
                seen.add(off)
                hits.append((f"{off:06X}", raw))
    hits.sort(key=lambda x: int(x[0], 16))
    return hits


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default="build/dkg_en.cue")
    ap.add_argument("--script", help="SYSD.GRP script name (e.g. 01_00.DAT)")
    ap.add_argument("--start", type=int, default=0, help="start index in extracted JP strings")
    ap.add_argument("--count", type=int, default=12, help="number of strings to display")
    ap.add_argument("--queue", help="pre-built TSV queue (id<TAB>hex_bytes)")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--frames", type=int, default=8000, help="max frames (strview stops early when done)")
    a = ap.parse_args(argv)

    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    if a.queue:
        q_path = Path(a.queue).resolve()
    elif a.script:
        buf = read_grp_entry(ROOT / "work/disc/tree/SYSD.GRP", a.script)
        strings = extract_script_jp_strings(buf)
        chunk = strings[a.start:a.start + a.count]
        if not chunk:
            sys.exit(f"No strings at {a.script}[{a.start}:{a.start + a.count}] (total {len(strings)})")
        q_path = (out_dir / "queue.tsv").resolve()
        with q_path.open("w", encoding="utf-8", newline="\n") as f:
            for sid, raw in chunk:
                f.write(f"{a.script}_{sid}\t{raw.hex()}\n")
        print(f"queued {len(chunk)}/{len(strings)} strings from {a.script} -> {q_path}")
    else:
        sys.exit("Specify --script or --queue")

    cmd = [
        sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"),
        a.rom, "--out", str(out_dir),
        "--script", str(ROOT / "tools/debug/strview.lua"),
        "--var", f"QUEUE={q_path.as_posix()!r}",
        "--debugger", "--frames", str(a.frames),
    ]
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode != 0:
        return r.returncode

    shots = sorted(out_dir.glob("sv_*.png"))
    print(f"captured {len(shots)} page shots in {out_dir}")
    if shots:
        sh = subprocess.run(
            [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/sheet.py"),
             *[str(p) for p in shots], "--out", str(out_dir / "sheet.png"), "--cols", "2"],
            cwd=ROOT,
        )
        return sh.returncode
    return 1


if __name__ == "__main__":
    sys.exit(main())
