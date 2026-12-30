"""Translator form: nothing of the source is lost, and composed English fits the box between key presses."""
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import batches  # noqa: E402
import tlform  # noqa: E402

LINE = ("{speed:00}{given:00}：{speed:04}{tick}{speed:7F}{nl}{pair}「{indent}そう{keep:01}だ。{speed:05}{tick}{speed:7F}"
        "{nl}行こう」{dedent}{wait}")


def row(jp, kind="render"):
    return {"jp": jp, "kind": kind, "bytes": "99"}


def test_parts_lose_nothing():
    for _, _, entries in batches.docs():
        for e in entries:
            if e["_row"]["kind"] == "render":
                assert "".join(tlform.parts(e["_row"]["jp"])) == tlform.GLUE.sub("", e["_row"]["jp"]), e["id"]


def test_view_and_compose():
    assert tlform.view(row(LINE), "dialogue") == ("Daik", "そうだ。行こう")
    out, pages, bad = tlform.compose(row(LINE), "That's right. Let's go.", "dialogue", 289)
    assert out == ("{speed:00}{given:00}:{speed:04}{tick}{speed:7F}{nl}\"{indent}That's right.{speed:05}{tick}{speed:7F} "
                   "Let's go.\"{dedent}{wait}")
    assert pages == [2] and not bad


def test_long_text_pages_before_it_scrolls_away():
    out, pages, bad = tlform.compose(row(LINE), "word " * 120 + "end.", "dialogue", 289)
    assert max(pages) == 4 and not bad and out.count("{page}") == len(pages) - 1
    for page in re.split(r"\{(?:page|wait)\}", out):
        assert page.count("{nl}") <= 3
        assert all(tlform.measure(line) <= 269 for line in page.split("{nl}"))


def test_a_pause_goes_on_along_the_same_line():
    out, pages, bad = tlform.compose(row(LINE), "Yes.[pause] No, wait.", "dialogue", 289)
    assert "Yes.{pause} No," in out and "{nl}No" not in out and pages == [2, 1] and not bad


def test_a_pause_breaks_the_line_when_the_next_word_does_not_fit():
    whole = "no question about it. We'll meet again real soon, won't we?"
    assert tlform.measure(whole) > 289
    out, _, bad = tlform.compose(row("あ{pause}い"), whole.replace(". ", ".[pause] "), "narration", 289)
    assert "it.{pause} We'll" in out and out.count("{nl}") == 1 and not bad
    full = "word " * 7 + "word"  # 8 words fill the line
    out, _, bad = tlform.compose(row("あ{pause}い"), full + ".[pause] Extraordinarily so.", "narration", 289)
    assert out == full + ".{pause}{nl}Extraordinarily so." and not bad


def test_every_composed_line_fits_and_keeps_its_words():
    """Independent of compose's own bookkeeping: the finished markup, cut where the engine really starts a line."""
    limits, wrong = batches.boxes(), []
    for _, _, entries in batches.docs():
        for e in entries:
            if e["_row"]["kind"] != "render" or e["box"] not in tlform.FLOW or not e["en"]:
                continue
            out, _, _ = tlform.compose(e["_row"], e["en"], e["box"], limits[e["id"]][1])
            _, speaker, _, opened, _, closed, _ = tlform.parts(e["_row"]["jp"])
            shown = re.sub(r"\{(?:nl|page|wait|clear)\}", "\n", out)
            for line in shown.split("\n"):  # the key prompt needs its own room after the last letter
                if tlform.measure(line) + tlform.ICON > limits[e["id"]][1]:
                    wrong.append((e["id"], tlform.measure(line), line))
            for press in re.split(r"\{(?:page|wait|clear|pause)\}", out):
                press = re.sub(r"^(?:\{nl\})+|(?:\{nl\})+$", "", press)  # a blank first or last line may scroll, as in JP
                if press.count("{nl}") >= tlform.LINES[e["box"]]:
                    wrong.append((e["id"], "scrolls unread", press))
            if not speaker and "[@" not in e["en"]:
                flat = tlform.TOKENS.sub("", re.sub(r"\{(?:given|family):..\}", "@", shown)).split()
                want = re.sub(r"\[(?:page|wait|clear|n)\]", " ", e["en"])
                want = re.sub(r"\[(?:Daik|Thompson|Prill|Bamul)\]", "@", want)
                want = tlform.TOKENS.sub("", re.sub(r"\[[^\]]*\]", "", want)).split()
                if "".join(flat).strip('"') != "".join(want).strip('"') or len(flat) != len(want):
                    wrong.append((e["id"], "words", flat, want))
    assert not wrong, f"{len(wrong)}: {wrong[:5]}"


def test_coloured_name_moves_with_the_english():
    jp = "{color:06}「{indent}ロープ」{dedent}{color:7F}を手に入れた"
    assert tlform.view(row(jp), "notice") == ("", "[c6]「ロープ」[/c]を手に入れた")
    assert tlform.compose(row(jp), 'Got [c6]"Rope"[/c]!', "notice", 208)[0] == 'Got {color:06}"Rope"{color:7F}!'


def test_fragments_keep_the_space_that_joins_them():
    assert tlform.compose(row("と"), " and ", "narration", 289)[0] == " and "
    assert tlform.compose(row("と{page}で"), " and[page] so", "narration", 289)[0] == " and{page}so"


def test_name_at_the_end_is_text():
    jp = "「{indent}やあ、{given:00}・{family:00}」{dedent}"
    assert tlform.view(row(jp), "dialogue")[1] == "やあ、[Daik]・[Thompson]"
    assert tlform.compose(row(jp), "Hey, [Daik] [Thompson]", "dialogue", 289)[0].endswith('{family:00}"{dedent}')


def test_header_pattern_is_not_exponential():
    start = time.time()
    tlform.view(row("あ" * 400), "narration")
    assert time.time() - start < 1


def test_same_text_same_field_shares_english():
    es = {e["id"]: e for _, _, entries in batches.docs() for e in entries}
    assert es["01_00.DAT_008204"]["same"] == "TITLE.TXT_000212"
    assert "same" not in es["TITLE.TXT_000212"]
