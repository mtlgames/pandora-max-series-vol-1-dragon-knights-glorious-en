"""Picture.encode: unchanged pictures come back whole, and an edit survives in every storage form."""
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402

pytestmark = pytest.mark.skipif(not gfx.TREE.exists(), reason="needs the unpacked disc")


# one packed part, several packed parts, a TIM
@pytest.mark.parametrize("name", ["GRAPH.GRP/N801.DIV", "GRAPH.GRP/KK001_0.DIV", "DKGD.BIN/TIT.TIM"])
def test_edit_round_trip(name):
    old = gfx.Picture(gfx.source(name))
    im = old.image()
    assert gfx.Picture(old.encode(im)).pixels == old.pixels
    colour = max(im.getdata(), key=lambda c: (c[3], sum(c[:3])))
    im.paste(colour, (1, 1, old.w-1, 5))
    new = gfx.Picture(old.encode(im))
    assert (new.w, new.h, new.palette) == (old.w, old.h, old.palette)
    assert list(new.image().getdata()) == list(im.getdata())
