"""Translator form of the extracted text, and the compiler from it back to renderer markup.

view(row)      Japanese without the noise (glue, typing pauses, wrap breaks, quote marks and tokens at either end)
compose(row)   English in translator form -> control markup for the insertion codec, wrapped, paged and paced

`en` in script/*.tsv holds the translator form of the "render" kind. Every other kind keeps its raw markup.
Engine facts (disassembled, 80023608..80024688): {wait} key then clear; {page} key then a new line, scrolling when the
box is full; {pause} key, then text continues on the same line. A full box scrolls without a key press, so no more
than the box's line count may pass between two key presses.
"""
from functools import lru_cache
from pathlib import Path
import re

from english_font import LATIN, width

ROOT = Path(__file__).resolve().parents[1]
TOKENS = re.compile(r"\{[^}]*\}")
GLUE = re.compile(r"\{(?:keep:..|pair|skip|flag|spacing:0[01])\}")
BEAT = re.compile(r"\{speed:(..)\}((?:\{tick\})+)\{speed:7F\}")
SLOW_BLANK = re.compile(r"\{speed:..\}([　])\{speed:7F\}")
# name_table at 80078FD8: given and family name of each party member
NAMES = {"{given:00}": "[Daik]", "{family:00}": "[Thompson]", "{given:01}": "[Prill]", "{given:06}": "[Bamul]"}
SYMBOLS = "○×△□☆★♥♪→←↑↓"  # the font's own two-byte glyphs, kept by tools/english_font.py
SHOWN = {"{page}": "[page]", "{wait}": "[wait]", "{pause}": "[pause]", "{clear}": "[clear]", "{big}": "[big]",
         "{small}": "[small]", "{string}": "[str]", "{color:7F}": "[/c]", "{color:07}": "[/c]", **NAMES}
FLOW = {"dialogue", "narration", "bonus"}
LINES = {"dialogue": 4, "narration": 8, "bonus": 3}
LEAD = {"notice_double": 2}
ICON = 20  # the key prompt sits after the last letter
NAME_PX = 63  # eight 9-pixel cells less the gap: a renamed hero


def pad_id(row):
    return row["id"].rsplit("_", 1)[0]


@lru_cache(None)
def speakers():
    """JP speaker label -> English, tbl/speakers.tsv."""
    path = ROOT / "tbl/speakers.tsv"
    if not path.exists():
        return {}
    rows = (line.split("\t") for line in path.read_text(encoding="utf-8").splitlines()[1:] if line)
    return {r[0]: r[1] for r in rows}


# One character per repeat: a nested {1,14} inside + backtracks exponentially on long narration.
HEADER = re.compile(r"((?:[^{}：「」。！？!\n　]|\{(?:given|family):..\}|？？？){1,20})：((?:\{(?:color|speed):..\}|\{tick\})*)(?:\{nl\}|$)")


def label(text):
    """Speaker label for people: tokens as names."""
    for k, v in NAMES.items():
        text = text.replace(k, v[1:-1])
    return text


def parts(jp):
    """(head, speaker, open quote, body, close quote, tail) of one render string; joined they are the glue-free JP."""
    s = GLUE.sub("", jp)
    m = re.match(r"(?:\{[^}]*\})*", s)
    head, s = m[0], s[m.end():]
    if NAMES.keys() & set(TOKENS.findall(head)):  # a name token is text, not a prefix
        cut = min(head.find(n) for n in NAMES if n in head)
        head, s = head[:cut], head[cut:]+s
    if "{string}" in head or re.search(r"\{(?:decimal|number|zero|hex):", head):
        cut = re.search(r"\{(?:string|decimal|number|zero|hex)", head).start()
        head, s = head[:cut], head[cut:]+s
    speaker = ""
    if m := HEADER.match(s):
        speaker, after = m[1], m[0][len(m[1]):]
        s = s[m.end():]
        head, name_tail = head, after
        m = re.match(r"(?:\{[^}]*\})*", s) if not any(s.startswith(n) for n in NAMES) else None
        if m and not re.search(r"\{(?:string|decimal|number|zero|given|family)", m[0]):
            name_tail += m[0]
            s = s[m.end():]
    else:
        name_tail = ""
        if (m := re.search(r"\{color:0[1-6]\}$", head)) and re.search(r"\{color:(?:07|7F)\}.", s):
            head, s = head[:m.start()], m[0]+s  # a coloured item name: the English may put words before it
    tail = ""
    while m := re.search(r"(\{[^}]*\}|　)$", s):
        if re.match(r"\{(?:string|decimal|number|zero|hex|given|family)", m[1]):
            break
        tail, s = m[1]+tail, s[:m.start()]
    opened = closed = ""
    if s.startswith("「") and (s.find("」") in (-1, len(s)-1)):
        m = re.match(r"「(?:\{(?:indent|speed:..|color:..)\})*", s)
        opened, s = m[0], s[m.end():]
    if s.endswith("」") and "「" not in s:
        m = re.search(r"(?:\{(?!string|decimal|number|zero|hex|given|family)[^}]*\})*」$", s)  # a name is text
        closed, s = s[m.start():], s[:m.start()]
    return head, speaker, name_tail, opened, s, closed, tail


def short_line(line):
    return len(TOKENS.sub("", line)) <= 12


def view(row, group=""):
    """JP body as the translator sees it, plus the speaker."""
    if row["kind"] != "render":
        return "", GLUE.sub("", row["jp"]) if row["kind"] in ("event", "legacy") else row["jp"]
    _, speaker, _, opened, s, closed, _ = parts(row["jp"])
    s = SLOW_BLANK.sub(r"\1", BEAT.sub("", s))
    s = re.sub(r"\{(?:speed|leading|spacing|font):..\}|\{tick\}|\{indent\}|\{dedent\}", "", s)
    s = HEADER.sub(lambda m: f"[@{label(m[1])}]" if m[1] in speakers() or m[1] in NAMES else m[0], s)
    out = ""
    for i, line in enumerate(chunks := s.split("{nl}")):
        out += line
        if i == len(chunks)-1:
            break
        after = re.split(r"\{(?:page|wait|clear)\}|\[@[^\]]*\]", line)[-1]
        plain = TOKENS.sub("", after)
        if group in FLOW and plain and (plain[-1] in "。？！…、" or not short_line(after)) \
                and not chunks[i+1].startswith(("　", "・")):
            continue
        out += "[n]"
    for k, v in SHOWN.items():
        out = out.replace(k, v)
    out = re.sub(r"\{color:0(.)\}", r"[c\1]", out)
    out = re.sub(r"\{(decimal|number|zero|hex):(..)\}", lambda m: f"[{m[1][:3]}{m[2]}]", out)
    return label(speaker), out.strip("　")


def restore(token):
    """[token] of the translator form -> the engine's command."""
    back = {v: k for k, v in SHOWN.items() if v != "[/c]"}
    if token in back:
        return back[token]
    if m := re.fullmatch(r"\[c(.)\]", token):
        return f"{{color:0{m[1]}}}"
    if m := re.fullmatch(r"\[(dec|num|zer|hex)(..)\]", token):
        return "{%s:%s}" % ({"dec": "decimal", "num": "number", "zer": "zero", "hex": "hex"}[m[1]], m[2])
    if token == "[n]":
        return "{nl}"
    return token


def measure(text):
    """Pixels of one line of markup: letters, renameable names, numbers and substitutions at their worst case."""
    px = gaps = 0
    big = False
    for t in re.findall(r"\{[^}]*\}|.", text):
        if t in NAMES:
            w = NAME_PX if t.endswith(":00}") else width(NAMES[t][1:-1])
        elif t == "{string}":
            w = 128
        elif m := re.match(r"\{(?:decimal|number|zero|hex):(..)\}", t):
            w = 9*((int(m[1], 16) & 15) or 5)
        elif t in ("{big}", "{small}"):
            big = t == "{big}"
            continue
        elif t.startswith("{"):
            continue
        else:
            if t not in LATIN and t not in SYMBOLS:
                raise ValueError(f"no glyph for {t!r}")
            w = LATIN[t][1] if t in LATIN else 15
        px += w*(2 if big else 1)
        gaps += 1
    return px + max(0, gaps-1)


def wrap(text, limit, lead=""):
    """Greedy word wrap of one paragraph into markup lines. `lead` is what the first line already holds (a {pause}
    goes on in place): lines[0] continues it, and is empty when not even the first word fits after it."""
    lines, cur = [], ""
    for i, word in enumerate(text.split(" ")):
        trial = f"{cur} {word}" if i else word
        if word and measure((lead+cur).strip()) and measure(lead+trial) > limit:
            lines.append(cur.rstrip())
            cur, lead = word, ""
        else:
            cur = trial
    return lines + [cur]


def beats(text):
    """Typing pauses after punctuation inside a string, with the original's 4 and 5 frame lengths."""
    text = re.sub(r"([.!?]['\"]?)(?= )", r"\1{speed:05}{tick}{speed:7F}", text)
    return re.sub(r"(,)(?= )", r"\1{speed:03}{tick}{speed:7F}", text)


def compose(row, en, group, limit):
    """(markup, [lines per box page], problems) for a render string in translator form."""
    head, speaker, name_tail, opened, _, closed, tail = parts(row["jp"])
    name_tail = name_tail.removeprefix("：")
    problems = []
    body = re.sub(r"\[[^\]]*\]", lambda m: m[0] if m[0].startswith("[@") else restore(m[0]), en)
    off = "{color:7F}" if "{color:7F}" in row["jp"] else "{color:07}"
    body = body.replace("[/c]", off)
    if group not in FLOW:
        lines = body.split("{nl}")
        for line in lines:
            if (w := measure(line)) > limit:
                problems.append(f"line {w}px over the {limit}px box: {TOKENS.sub('', line)!r}")
        if len(lines) > max(LEAD.get(group, 1), row["jp"].count("{nl}")+1):
            problems.append(f"{len(lines)} lines in a one-line field")
        quoted = ('"' if opened else "") + body + ('"' if closed else "")
        if "{nl}" in quoted and "{leading:" not in head and (lm := re.search(r"\{leading:..\}", row["jp"])):
            quoted = quoted.replace("{nl}", lm[0] + "{nl}", 1)
        if re.search("[　]{2,}", row["jp"]) and group in ("notice", "notice_double", "banner") and len(lines) == 1:
            pad = max(0, (limit-measure(body))//2) // (width(" ")+1)
            quoted = " "*pad + quoted
        tail_ = re.sub("　", "", tail)
        return head + (name_mark(speaker) + name_tail if speaker else "") + quoted + tail_, [len(lines)], problems

    most = LINES[group]
    text_px = limit - ICON - (width('"')+1 if opened else 0)  # {indent} lines the text up behind the opening quote
    if closed:
        body = body.rstrip() + '"'  # wrapped with the last word: it takes room on the last line
    used, pages = 1 if speaker else 0, []
    out = head + (name_mark(speaker) + name_tail if speaker else "")
    if opened:
        out += '"' + opened[1:]
    line, paused = "", False  # what the line being drawn holds, and whether it goes on after a {pause}
    for piece in re.split(r"(\{(?:page|wait|clear|pause|nl)\}|\[@[^\]]*\])", body):
        if piece in ("{page}", "{wait}", "{clear}"):
            pages.append(used)
            out, used, line, paused = out.rstrip() + piece, 0, "", False
        elif piece == "{pause}":
            pages.append(used)
            out, used, paused = out + piece, 1, True
        elif piece == "{nl}":
            out, line, paused = out + piece, "", False
        elif piece.startswith("[@"):
            out, line, paused = out + name_mark(piece[2:-1]) + "{nl}", "", False
            used += 1
        elif piece.strip():
            if piece[0] == " " and not (pages or used or opened):
                out, line = out + " ", " "  # the string goes on after a name or item the game has just drawn
            text = piece.rstrip() if paused else piece.strip()
            for i, new in enumerate(wrap(text, text_px, line)):
                if i:
                    out, line, paused = out + "{nl}", "", False
                if not paused:
                    if used >= most:
                        pages.append(used)
                        out, used = re.sub(r"(\{nl\})+$", "", out) + "{page}", 0
                    used += 1
                out, line = out + new, line + new
                if (w := measure(line)) > text_px:
                    problems.append(f"word wider than the box ({w}px)")
            if piece.endswith(" "):
                out, line = out + " ", line + " "
    pages.append(used)
    out += closed.replace("」", "")
    out = beats(out) if BEAT.search(row["jp"]) else out
    # A trailing {pause} leaves the cursor mid-line for the next script string (no space, wrong wrap).
    # Switch it to {page} so the continuation starts cleanly on a new line, except when followed by bare 」.
    tail_ = tail.replace("　", "")
    if tail_.endswith("{pause}") and not closed and row.get("id") != "01_02.DAT_016512" and body.rstrip().endswith((".", "!", "?", '"')):
        tail_ = tail_[:-7] + "{page}"
    return out + tail_, pages, problems


def name_mark(jp):
    """Speaker label in English; the hero's and fairy's come from the name table."""
    for token, shown in NAMES.items():
        if jp in (token, shown[1:-1]):
            return token + ":"
        if jp.startswith(token):  # "{given:00}＆子分たち", "{given:01}の声"
            rest = jp[len(token):]
            return token + {"の声": "'s Voice"}.get(rest, " " + speakers().get(rest, rest)) + ":"
    return speakers().get(jp, jp) + ":"
