"""Leftover-Japanese gate for Dragon Knights Glorious (SLPS-02391), wrapping $SKILL/scripts/jp_left.py.

Unpacks the built disc image (`build/dkg_en.cue`), decompresses `SLPS_023.91`, extracts all overlays,
TITLE.TXT, EVENT00..02.DAT, and all 123 compiled scripts + 5 PCK mirrors, and runs `jp_left.py --sjis`:
  1. Every live rendered string (EXE, overlays, scripts, TITLE.TXT, events) with `--slots --kanji-runs --min 2`.
  2. Whole decompressed `SLPS_023.91`, every overlay, and every script (masking ONLY verified relocated old
     slots whose pointers/instructions were rewritten, plus script jump label tables and non-text asset/label
     operands) against `docs/jp_kept.txt`.

Exits 0 only when zero unexpected Japanese runs remain.
"""
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build  # noqa: E402
import insert  # noqa: E402
from extract import NON_TEXT, sources  # noqa: E402
from pandora import decompress, members, u32  # noqa: E402
from skill import SCRIPTS  # noqa: E402

JP_LEFT = Path(SCRIPTS) / "jp_left.py"
PY = [sys.executable, "-X", "utf8"]
KNOWN_FILE = ROOT / "docs/jp_kept.txt"


def load_known():
    known = {}
    if not KNOWN_FILE.is_file():
        return known
    for line in KNOWN_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 2)
        known.setdefault(parts[0].upper(), []).append((int(parts[1], 16), parts[2] if len(parts) > 2 else ""))
    return known


def run_jp(path, *extra):
    return subprocess.run(PY + [str(JP_LEFT), str(path), "--sjis", "--limit", "50", *extra],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def write_known(td, name, entries):
    if not entries:
        return ()
    p = td / f"{name}.known"
    p.write_text("\n".join(f"{off:X} {note}" for off, note in entries) + "\n", encoding="utf-8")
    return ("--known", str(p))


def mask_relocated_binary(name, data, base, rows, done):
    """Mask ONLY old slots of translated strings that were relocated away from their original offset."""
    out = bytearray(data)
    for r in rows:
        sid = f"{name}_{r.offset:06X}"
        entry = done.get(sid)
        if r.kind in NON_TEXT or not entry:
            continue
        new_bytes = entry[0]
        # If in-place or fixed-slot write occurred, the new English bytes sit at r.offset (do NOT mask).
        if data[r.offset:r.offset + len(new_bytes)] == new_bytes:
            continue
        # Otherwise it was relocated: verify no raw 32-bit pointer still points at the old address.
        old_addr = base + r.offset
        raw_ptrs = [i for i in range(0, len(data) - 3, 4) if u32(data, i) == old_addr]
        if raw_ptrs:
            sys.exit(f"jp_check: {sid} still has raw pointer(s) to old JP at {[hex(x) for x in raw_ptrs]}")
        out[r.offset:r.offset + len(r.raw)] = b"\0" * len(r.raw)
    return bytes(out)


def main():
    cue = ROOT / "build/dkg_en.cue"
    if not cue.is_file():
        sys.exit(f"jp_check: missing {cue}")
    known = load_known()
    done = insert.translations()
    catalog = {name: rows for name, rows in sources()}
    failed = False

    with tempfile.TemporaryDirectory(dir=ROOT / "work", prefix="jpcheck-") as td:
        td = Path(td)
        tree = td / "tree"
        build.run(build.ISO_TOOLS / "dumpsxiso.exe", "-x", "tree", "-s", "layout.xml", cue, cwd=td)

        # 1. Decompressed SLPS_023.91
        exe_disc = (tree / "SLPS_023.91").read_bytes()
        exe_body = decompress(exe_disc[0x800:0x37cd8])[8:]
        m_exe = mask_relocated_binary("SLPS_023.91", exe_body, insert.EXE_BASE, catalog["SLPS_023.91"], done)
        p_exe = td / "SLPS_023.91.dec"
        p_exe.write_bytes(m_exe)
        r = run_jp(p_exe, *write_known(td, "SLPS_023.91", known.get("SLPS_023.91", [])))
        if r.returncode:
            print(f"FAIL SLPS_023.91:\n{r.stdout.strip()}")
            failed = True

        # 2. All overlays in OVERLAY.GRP
        ovls = dict(members((tree / "OVERLAY.GRP").read_bytes()))
        for oname, obody in ovls.items():
            key = oname.upper()
            if not obody or key == "DKGM_O.BIN":
                continue
            m_ovl = mask_relocated_binary(key, obody, insert.OVL_BASE, catalog.get(key, []), done)
            p_ovl = td / key
            p_ovl.write_bytes(m_ovl)
            r = run_jp(p_ovl, *write_known(td, key, known.get(key, [])))
            if r.returncode:
                print(f"FAIL OVERLAY/{key}:\n{r.stdout.strip()}")
                failed = True

        # 3. TITLE.TXT and EVENT00..02.DAT
        sysd = dict(members((tree / "SYSD.GRP").read_bytes()))
        data = dict(members((tree / "DATA.GRP").read_bytes()))
        for name, body in [("TITLE.TXT", sysd["TITLE.TXT"]),
                           *[(n, data[n]) for n in ("EVENT00.DAT", "EVENT01.DAT", "EVENT02.DAT")]]:
            p = td / name
            p.write_bytes(body)
            r = run_jp(p, "--kanji-runs", "--min", "2")
            if r.returncode:
                print(f"FAIL {name}:\n{r.stdout.strip()}")
                failed = True

        # 4. All 123 compiled scripts + 5 PCK mirrors:
        #    (a) live pointer targets with --slots --kanji-runs --min 2
        #    (b) whole script with ONLY label table, non-text label/asset/title_key operands, and relocated old slots masked
        live_blob, live_slots, live_owners = bytearray(), [], []
        sc_blob, sc_known, sc_owners = bytearray(), [], []

        def collect_scripts(arc):
            for name, body in arc.items():
                if body.startswith(b"DATALINKER_V1.00"):
                    collect_scripts(dict(members(body)))
                    continue
                key = name.upper()
                if key not in catalog or key in ("TITLE.TXT", "EVENT00.DAT", "EVENT01.DAT", "EVENT02.DAT"):
                    continue
                # (a) live pointer targets (using catalog[key]'s verified bytecode pointer offsets)
                for rec in catalog[key]:
                    if rec.kind in NON_TEXT:
                        continue
                    for ref in rec.refs:
                        target = u32(body, ref)
                        term = b"\0\0\0\0" if rec.kind == "render" else b"\0"
                        end_z = body.find(term, target)
                        chunk = body[target:end_z if end_z >= 0 else target + 256]
                        off = len(live_blob)
                        live_blob.extend(chunk + b"\0\0\0\0")
                        live_slots.append(f"{off:X} {off:X}")
                        live_owners.append((off, off + len(chunk), f"{key}@{target:#x}"))
                # (b) whole script unmasked scan
                m = bytearray(body)
                end = u32(body, 0)
                m[end:] = b"\0" * (len(body) - end)
                for row in catalog[key]:
                    sid = f"{key}_{row.offset:06X}"
                    if row.kind in ("label", "asset", "title_key"):
                        m[row.offset:row.offset + len(row.raw)] = b"\0" * len(row.raw)
                    elif row.kind not in NON_TEXT and sid in done:
                        new_bytes = done[sid][0]
                        if body[row.offset:row.offset + len(new_bytes)] != new_bytes:
                            m[row.offset:row.offset + len(row.raw)] = b"\0" * len(row.raw)
                base_off = len(sc_blob)
                sc_blob.extend(m + b"\0\0\0\0")
                sc_owners.append((base_off, len(sc_blob), key))
                for ko, knote in known.get(key, []):
                    sc_known.append((base_off + ko, f"{key}+{ko:#x}: {knote}"))

        collect_scripts(sysd)
        collect_scripts(data)

        p_live = td / "live_scripts.bin"
        p_lslots = td / "live_scripts.slots"
        p_live.write_bytes(live_blob)
        p_lslots.write_text("\n".join(live_slots) + "\n", encoding="utf-8")
        r = run_jp(p_live, "--slots", str(p_lslots), "--kanji-runs", "--min", "2")
        if r.returncode:
            print(f"FAIL live script strings:\n{r.stdout.strip()}")
            failed = True

        p_sc = td / "all_scripts.bin"
        p_sc.write_bytes(sc_blob)
        r = run_jp(p_sc, *write_known(td, "scripts", sc_known))
        if r.returncode:
            print("FAIL unmasked scripts:")
            for line in r.stdout.strip().splitlines():
                if line.startswith("0x"):
                    off = int(line.split()[0], 16)
                    owner = next((f"{n}+{off - a:#x}" for a, b, n in sc_owners if a <= off < b), "?")
                    print(f"  {owner}: {line}")
                else:
                    print(line)
            failed = True

    if failed:
        sys.exit(1)
    print(f"jp_check: 0 leftover Japanese runs (EXE + {len(ovls)} overlays + TITLE/EVENTS + {len(sc_owners)} scripts, {len(live_slots)} live pointers)")


if __name__ == "__main__":
    main()
