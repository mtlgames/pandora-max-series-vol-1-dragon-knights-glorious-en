"""Trailer cues (tbl/risutora_subs.tsv): each one can be read in the time it is up."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import tlform  # noqa: E402

FPS, FRAMES = 15, 1389
# First frame of each new picture, read off the decoded movie: a cue may run over black, never into the next picture.
SHOTS = [34, 68, 112, 143, 175, 198, 522, 576, 658, 696, 735, 773, 803, 833, 863, 886, 945, 1033, 1250]


def test_cues_can_be_read():
    head, *rows = [r.split("\t") for r in (ROOT / "tbl/risutora_subs.tsv").read_text(encoding="utf-8").splitlines()]
    assert head == ["first", "last", "place", "jp", "en", "source"]
    before, bad = -1, []
    for first, last, place, jp, en, _ in rows:
        first, last, lines = int(first), int(last), en.split("|")
        frames = last - first + 1
        if not before < first <= last < FRAMES:
            bad.append((en, "overlaps the cue before, or runs past the movie"))
        if frames < FPS or len(en) * FPS > 15 * frames:
            bad.append((en, f"{len(en)*FPS/frames:.0f} characters a second over {frames} frames"))
        if len(lines) > 2 or max(map(len, lines)) > 40 or max(map(tlform.measure, lines)) > 288:
            bad.append((en, "over 2 lines of 40 characters or 288 px"))
        if any(first < cut <= last for cut in SHOTS):
            bad.append((en, "runs into the next picture"))
        if place not in ("top", "bottom") or not jp or re.search("[^ -~]", en):
            bad.append((en, "place, Japanese or characters"))
        before = last
    assert not bad
