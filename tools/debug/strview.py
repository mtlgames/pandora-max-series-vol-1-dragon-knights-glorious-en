"""String viewer driver for Dragon Knights Glorious (SLPS-02391).

Extracts raw strings from a SYSD.GRP compiled script (or a TSV of id<TAB>hex) into a queue file,
runs tools/debug/strview.lua in PCSX-Redux, and builds a contact sheet of every rendered page.

    python -X utf8 tools/debug/strview.py --rom build/dkg_en.cue --script 01_00.DAT --start 0 --count 10 --out work/qa/strview_test
    python -X utf8 tools/debug/strview.py --rom build/dkg_en.cue --queue my_strings.tsv --out work/qa/strview_custom
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402
from dkg_text import LOOSE, script_records  # noqa: E402
from pandora import members  # noqa: E402


def read_grp_entry(grp_path: Path, name: str) -> bytes:
    for fname, payload in members(grp_path.read_bytes()):
        if fname.upper() == name.upper():
            return payload
    raise KeyError(f"{name} not found in {grp_path}")


def extract_script_jp_strings(buf: bytes) -> list[tuple[str, bytes]]:
    """Use complete renderer records, including NULs inside control arguments."""
    return [(f"{r.offset:06X}", r.raw) for r in script_records(buf) if r.kind == "render"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default="build/dkg_en.cue")
    ap.add_argument("--script", help="SYSD.GRP script name (e.g. 01_00.DAT)")
    ap.add_argument("--start", type=int, default=0, help="start index in extracted JP strings")
    ap.add_argument("--count", type=int, default=12, help="number of strings to display")
    ap.add_argument("--queue", help="pre-built TSV queue (id<TAB>hex_bytes)")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--frames", type=int, default=8000, help="max frames (strview stops early when done)")
    ap.add_argument("--probe-widths", action="store_true", help="log every rendered pen position and fallback")
    a = ap.parse_args(argv)

    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    if a.queue:
        q_path = Path(a.queue).resolve()
    elif a.script:
        a.script = a.script.upper()
        grp = "DATA.GRP" if a.script in LOOSE else "SYSD.GRP"
        buf = read_grp_entry(ROOT / "work/disc/tree" / grp, a.script)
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
    if a.probe_widths:
        cmd.extend(["--var", "PROBE_WIDTHS=1"])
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
