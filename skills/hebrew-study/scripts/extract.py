#!/usr/bin/env python3
"""Extract text and structure from course materials into slide-numbered JSON.

Usage:
  extract.py FILE [FILE ...] [--cache-dir DIR] [--force]
  extract.py FILE --dump [--range 3-12]

Supported: .pdf, .pptx, .docx, .md, .txt
Dependencies: PyMuPDF (pymupdf / fitz) for PDF. python-pptx and python-docx are optional
upgrades; without them .pptx/.docx go through LibreOffice (soffice --headless) to PDF first.

Output: one JSON per source file in the cache dir (default: ./.study-cache/), shaped as
  {"source": ..., "kind": ..., "unit_label": "שקף|עמוד|סעיף", "units": [{"n", "title", "text", "notes"}],
   "visual_order_fixed": bool, "warnings": [...]}
Every unit is one slide / page / section, so later stages can cite "מצגת 2, שקף 14".
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)

KEEP_NIQQUD = False
HEB = re.compile(r"[֐-׿]")
HEB_WORD = re.compile(r"[א-ת]{2,}")
FINALS = set("ךםןףץ")
COMMON = {"של", "את", "על", "הוא", "היא", "זה", "עם", "גם", "כל", "יש", "כי", "מה", "אבל", "אשר", "בין",
          "הם", "אני", "כמו", "לא", "או", "אם", "כך", "כאשר", "אחרי", "לפני", "בתוך", "ולכן", "למשל"}
COMMON_REV = {w[::-1] for w in COMMON}
MIRROR = {"(": ")", ")": "(", "[": "]", "]": "[", "{": "}", "}": "{", "<": ">", ">": "<"}
LTR_RUN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9 ._/\-+#:%@=]*[A-Za-z0-9])?")
LEADING_PUNCT = re.compile(r"^([:.,;!?])\s*(.+)$")


# ---------------------------------------------------------------- Hebrew order fixes

def visual_score(text):
    """Positive when Hebrew words look letter-reversed (visual order), ~0 when logical."""
    words = HEB_WORD.findall(text)
    if len(words) < 8:
        return 0.0
    start_final = sum(w[0] in FINALS for w in words)
    end_final = sum(w[-1] in FINALS for w in words)
    common = sum(w in COMMON for w in words)
    rev_common = sum(w in COMMON_REV for w in words)
    return ((start_final - end_final) + 2 * (rev_common - common)) / len(words)


def fix_visual_line(line):
    """Turn a visual-order line (letters reversed) back into logical order.

    Reverse the whole line (mirroring brackets), then un-reverse Latin/digit runs so that
    English words and numbers read correctly again.
    """
    rev = "".join(MIRROR.get(c, c) for c in reversed(line))
    return LTR_RUN.sub(lambda m: m.group(0)[::-1], rev)


def fix_leading_punct(line):
    """Hebrew PDFs often emit the sentence-final punctuation at the start of the line."""
    m = LEADING_PUNCT.match(line)
    if m and HEB.search(m.group(2)):
        return m.group(2) + m.group(1)
    return line


BIDI_CONTROLS = re.compile(r"[‎‏‪-‮⁦-⁩﻿]")
DOT_LEADERS = re.compile(r"(?:\s*\.){4,}\s*")
# "( מצב המכונהMachine State" + a lone ")" line: the Hebrew term with its English gloss, parens mirrored.
GLUED_GLOSS = re.compile(r"\(\s*([^()\n]*?[א-ת])\s?([A-Za-z][^()\n]*?)\s*(?:\n\)|\)|$)", re.MULTILINE)
# ")תהליכים של אותה תוכנית (למשל ..." : a Hebrew parenthetical whose brackets came out swapped.
SWAPPED_PARENS = re.compile(r"^\)([^()\n]*)\(([^()\n]*?)([.:;,]?)$", re.MULTILINE)


def fix_parens(text):
    text = re.sub(r"\n\s*[()]\s*\n", "\n", text)          # lone bracket lines
    text = GLUED_GLOSS.sub(r"\1 (\2)", text)
    text = SWAPPED_PARENS.sub(r"\1(\2)\3", text)
    return text


NIQQUD = re.compile(r"[֑-ׇ]")
GARBLE = re.compile(r"([א-ת])\1\1")  # the same Hebrew letter three times in a row


def garble_ratio(text):
    words = HEB_WORD.findall(text)
    if len(words) < 20:
        return 0.0
    return sum(1 for w in words if GARBLE.search(w)) / len(words)


def clean_text(text, visual):
    out = []
    text = BIDI_CONTROLS.sub("", text)
    if not KEEP_NIQQUD:
        text = NIQQUD.sub("", text)  # vowel points are noise for study text and often come out doubled
    text = DOT_LEADERS.sub(" … ", text)
    for raw in text.splitlines():
        line = re.sub(r"[ \t ]+", " ", raw).strip()
        if not line:
            out.append("")
            continue
        if visual:
            line = fix_visual_line(line)
        line = fix_leading_punct(line)
        # PDF extraction often drops the space between a Hebrew word and a number ("פרק4", "1הרעיון").
        line = re.sub(r"([א-ת])(\d)", r"\1 \2", line)
        line = re.sub(r"(\d)([א-ת])", r"\1 \2", line)
        # ...and between a Hebrew word and a glued English term ("באמצעותImpacket").
        line = re.sub(r"([א-ת])([A-Za-z])", r"\1 \2", line)
        line = re.sub(r"([A-Za-z])([א-ת])", r"\1 \2", line)
        out.append(line)
    text = "\n".join(out)
    text = fix_parens(text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def guess_title(text, page_like=False):
    """First short line that looks like a heading: has letters, is not a bare section number.
    On book-style pages (page_like) a lone short word is usually a table header, so ask for two words."""
    candidates = [l for l in text.splitlines() if l.strip()][:8]
    for line in candidates:
        line = line.strip().strip("(")
        letters = len(re.findall(r"[A-Za-zא-ת]", line))
        if not (3 <= len(line) <= 80 and letters >= 3) or line.endswith((".", ",", ";")) \
                or re.fullmatch(r"[\d.\s]+", line):
            continue
        if page_like and len(line.split()) < 2 and len(line) < 12:
            continue
        return line
    return ""


# ---------------------------------------------------------------- reading order from geometry

LATIN_OR_DIGIT = re.compile(r"[A-Za-z0-9]")


def restore_ltr_runs(tokens, words=None):
    """In a right-to-left line, put runs of English/number tokens back in left-to-right order.
    A run starts and ends with a Latin token and may hold punctuation-only tokens inside.
    `words` (the text of each token) lets callers reorder indexes instead of strings."""
    words = tokens if words is None else words
    kinds = ["heb" if HEB.search(w) else ("ltr" if re.search(r"[A-Za-z]", w) else "neutral") for w in words]
    out, i = list(tokens), 0
    while i < len(tokens):
        if kinds[i] != "ltr":
            i += 1
            continue
        j = i
        k = i + 1
        while k < len(tokens) and kinds[k] != "heb":
            if kinds[k] == "ltr":
                j = k
            k += 1
        out[i:j + 1] = reversed(tokens[i:j + 1])
        i = j + 1
    return out


BRACKET_SWAP = str.maketrans("()[]{}", ")(][}{")
END_PUNCT = re.compile(r"^[.,:;!?]+")
LEADING_OP = re.compile(r"^([+\-*/=<>!&|%^]{1,3})([A-Za-z_]\w*)$")


NUMBER_OR_CHAR = re.compile(r"\d[\d,.]*\d|\d|.")


def fix_rtl_token(tok):
    """Undo visual storage of neutral characters inside one word of a right-to-left line:
    ")PC(" -> "(PC)", "?)Thread(" -> "(Thread)?", ":משתפים" -> "משתפים:", "++counter" -> "counter++",
    "25(" -> "(25", ".0-" -> "-0.", ":3" -> "3:"."""
    if not re.search(r"[A-Za-zא-ת]", tok):
        # digits and neutrals only: the pieces sit in visual order, so reverse them (numbers stay whole)
        return "".join(reversed(NUMBER_OR_CHAR.findall(tok)))
    lead = END_PUNCT.match(tok)
    lead = lead.group(0) if lead else ""
    core = tok[len(lead):]
    opens, closes = core.endswith(("(", "[", "{")), core.startswith((")", "]", "}"))
    if opens and closes:
        return core.translate(BRACKET_SWAP) + lead
    if opens:
        return core[-1] + core[:-1] + lead
    if closes and len(core) > 1:
        return core[1:] + core[0] + lead
    m = LEADING_OP.match(core)
    if m:
        core = m.group(2) + m.group(1)
    if lead and lead == "." and len(core) >= 2 and core.isupper() and not HEB.search(core):
        return tok  # a name such as ".NET", not a sentence-final period
    return core + lead


def join_rtl(ws):
    """Join words already sorted right to left; words that touch on the page are one word."""
    out = ""
    prev = None
    for t in ws:
        piece = fix_rtl_token(t[4])
        if prev is None:
            out = piece
        elif max(prev[0] - t[2], t[0] - prev[2]) < 0.8 or re.fullmatch(r"[.,:;!?)\]}]+", piece):
            out += piece
        else:
            out += " " + piece
        prev = t
    return out


def stores_hebrew_left_to_right(page):
    """True when the PDF stores Hebrew words in visual (left-to-right) order, as browsers do.
    Producers that store logical order (PowerPoint, LibreOffice, Word) keep their own order."""
    inc = dec = 0
    lines = {}
    for w in page.get_text("words", sort=False):
        if HEB.search(w[4]):
            lines.setdefault((w[5], w[6]), []).append(w)
    for ws in lines.values():
        ws.sort(key=lambda w: w[7])
        for a, b in zip(ws, ws[1:]):
            if b[0] > a[0]:
                inc += 1
            elif b[0] < a[0]:
                dec += 1
    return inc > dec and inc >= 3


def page_text_by_geometry(page):
    """Rebuild each line from word positions: Hebrew-led lines right to left, others left to right.
    Some PDF producers (browsers, some PowerPoint exports) store a Hebrew line's words left to right,
    which plain extraction returns as reversed word order."""
    words = page.get_text("words", sort=False)
    if not words:
        return ""
    lines = {}
    for x0, y0, x1, y1, w, b, l, _n in words:
        lines.setdefault((b, l), []).append((x0, y0, x1, y1, w))
    rtl_page = sum(1 for w in words if HEB.search(w[4])) >= sum(1 for w in words if re.search(r"[A-Za-z]", w[4]))
    built = []
    for (b, l), ws in lines.items():
        heb = sum(1 for t in ws if HEB.search(t[4]))
        ltr = sum(1 for t in ws if re.search(r"[A-Za-z]", t[4]))
        if heb and heb >= ltr:
            ws.sort(key=lambda t: -t[2])
            # put English runs back in reading order, keeping each word's geometry for the joins
            order = restore_ltr_runs(list(range(len(ws))), [ws[i][4] for i in range(len(ws))])
            seq = [list(ws[i]) for i in order]
            # an English phrase in brackets spread over words: ")Race" ... "Condition(" -> "(Race" ... "Condition)"
            i = 0
            while i < len(seq):
                if HEB.search(seq[i][4]) or not re.search(r"[A-Za-z]", seq[i][4]):
                    i += 1
                    continue
                j = i
                while j + 1 < len(seq) and not HEB.search(seq[j + 1][4]):
                    j += 1
                if j > i and seq[i][4].startswith(")") and seq[j][4].endswith("("):
                    seq[i][4] = "(" + seq[i][4][1:]
                    seq[j][4] = seq[j][4][:-1] + ")"
                i = j + 1
            text = join_rtl(seq)
        elif rtl_page and re.match(r"^[.,:;!?]+[^\s.,:;!?]", " ".join(t[4] for t in sorted(ws, key=lambda t: t[0]))):
            # an English-only tail of a Hebrew sentence wrapped onto its own line (".++counter")
            ws.sort(key=lambda t: -t[2])
            text = join_rtl(ws)
        else:
            ws.sort(key=lambda t: t[0])
            text = " ".join(t[4] for t in ws)
        top = min(t[1] for t in ws)
        edge = max(t[2] for t in ws) if rtl_page else -min(t[0] for t in ws)
        built.append((b, top, edge, text))
    # blocks top to bottom (right to left on Hebrew pages when side by side), lines inside a block by height
    block_pos = {}
    for b, top, edge, _ in built:
        bt, be = block_pos.get(b, (top, edge))
        block_pos[b] = (min(bt, top), max(be, edge))
    built.sort(key=lambda r: (round(block_pos[r[0]][0] / 4), -block_pos[r[0]][1], r[0], r[1]))
    out, prev_block = [], None
    for b, _, _, text in built:
        if prev_block is not None and b != prev_block:
            out.append("")
        out.append(text)
        prev_block = b
    return "\n".join(out)


# ---------------------------------------------------------------- readers

def read_pdf(path, unit_label=None):
    try:
        import pymupdf as fitz  # type: ignore
    except ImportError:
        import fitz  # type: ignore
    doc = fitz.open(path)
    pages = []
    for page in doc:
        blocks = page.get_text("blocks", sort=True)
        txt = "\n".join(b[4] for b in blocks if b[6] == 0) if blocks else page.get_text("text")
        pages.append(txt)
    sample = "\n".join(pages[: min(5, len(pages))])
    visual = visual_score(sample) > 0.05
    if unit_label is None:
        rect = doc[0].rect if len(doc) else None
        unit_label = "שקף" if rect is not None and rect.width > rect.height else "עמוד"
    units = []
    garbled = []
    geometry_pages = []
    for i, txt in enumerate(pages, 1):
        page_visual = visual or visual_score(txt) > 0.05
        if not page_visual:
            # Letters are in logical order, but some producers (browsers) store a Hebrew line's words
            # left to right; then the word order comes from the page geometry. Letter-reversed (visual)
            # pages keep the older whole-line fix, and logical-order producers keep their own order.
            try:
                if stores_hebrew_left_to_right(doc[i - 1]):
                    geo = page_text_by_geometry(doc[i - 1])
                    if geo.strip():
                        txt = geo
                        geometry_pages.append(str(i))
            except Exception:
                pass
        clean = clean_text(txt, page_visual)
        if garble_ratio(clean) > 0.03:
            garbled.append(str(i))
        units.append({"n": i, "title": guess_title(clean, page_like=(unit_label == "עמוד")), "text": clean, "notes": ""})
    warnings_ = []
    if visual:
        warnings_.append("Hebrew text was stored in visual order and was re-ordered heuristically; "
                         "check ligature-heavy words and brackets.")
    if geometry_pages:
        warnings_.append(f"Hebrew words were stored left to right and were re-ordered by position on "
                         f"{unit_label} {', '.join(geometry_pages)}; check brackets and mixed English lines.")
    if garbled:
        warnings_.append(f"Possible font-encoding garbling (repeated letters) on {unit_label} {', '.join(garbled)}; "
                         "compare with the original page before quoting.")
    if sum(1 for u in units if not u["text"]) > len(units) / 2:
        warnings_.append("Most pages have no extractable text; the PDF may be scanned images (needs OCR).")
    return {"kind": "pdf", "unit_label": unit_label, "units": units,
            "visual_order_fixed": visual, "warnings": warnings_}


def soffice_to_pdf(path, tmpdir):
    exe = shutil.which("soffice") or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    if not os.path.exists(exe) and not shutil.which("soffice"):
        raise RuntimeError("LibreOffice (soffice) not found; install it or pip install python-pptx python-docx")
    subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", tmpdir, path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    out = os.path.join(tmpdir, os.path.splitext(os.path.basename(path))[0] + ".pdf")
    if not os.path.exists(out):
        raise RuntimeError("LibreOffice conversion produced no PDF for " + path)
    return out


def read_pptx(path):
    try:
        from pptx import Presentation  # type: ignore
        from pptx.util import Emu  # noqa: F401
    except ImportError:
        with tempfile.TemporaryDirectory() as tmp:
            res = read_pdf(soffice_to_pdf(path, tmp), unit_label="שקף")
        res["kind"] = "pptx"
        res["warnings"].append("python-pptx not installed: slides read via LibreOffice->PDF, speaker notes lost. "
                               "pip install python-pptx for notes and true slide titles.")
        return res
    prs = Presentation(path)
    units = []
    for i, slide in enumerate(prs.slides, 1):
        title = ""
        parts = []
        for shape in slide.shapes:
            if not shape.has_text_frame:
                if getattr(shape, "has_table", False) and shape.has_table:
                    for row in shape.table.rows:
                        parts.append(" | ".join(c.text.strip() for c in row.cells))
                continue
            text = "\n".join(p.text for p in shape.text_frame.paragraphs).strip()
            if not text:
                continue
            is_title = shape == getattr(slide.shapes, "title", None)
            if is_title and not title:
                title = text.replace("\n", " ")
            else:
                parts.append(text)
        notes = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
            notes = slide.notes_slide.notes_text_frame.text.strip()
        body = clean_text("\n".join(parts), False)
        units.append({"n": i, "title": title or guess_title(body), "text": body, "notes": notes})
    return {"kind": "pptx", "unit_label": "שקף", "units": units, "visual_order_fixed": False, "warnings": []}


def read_docx(path):
    try:
        import docx  # type: ignore
    except ImportError:
        with tempfile.TemporaryDirectory() as tmp:
            res = read_pdf(soffice_to_pdf(path, tmp), unit_label="עמוד")
        res["kind"] = "docx"
        res["warnings"].append("python-docx not installed: document read via LibreOffice->PDF, split by page, "
                               "not by heading. pip install python-docx for section structure.")
        return res
    d = docx.Document(path)
    sections = []
    cur = {"title": "", "lines": []}
    for p in d.paragraphs:
        style = (p.style.name or "") if p.style is not None else ""
        txt = p.text.strip()
        if not txt:
            continue
        if style.startswith(("Heading", "Title")) or "כותרת" in style:
            if cur["lines"] or cur["title"]:
                sections.append(cur)
            cur = {"title": txt, "lines": []}
        else:
            cur["lines"].append(txt)
    if cur["lines"] or cur["title"]:
        sections.append(cur)
    for t in d.tables:
        rows = [" | ".join(c.text.strip() for c in r.cells) for r in t.rows]
        if sections:
            sections[-1]["lines"].extend(rows)
        else:
            sections.append({"title": "", "lines": rows})
    units = [{"n": i, "title": s["title"], "text": clean_text("\n".join(s["lines"]), False), "notes": ""}
             for i, s in enumerate(sections, 1)]
    return {"kind": "docx", "unit_label": "סעיף", "units": units, "visual_order_fixed": False, "warnings": []}


def read_markdown(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    sections = []
    cur = {"title": "", "lines": []}
    in_code = False
    for line in lines:
        if line.strip().startswith("```"):
            in_code = not in_code
            cur["lines"].append(line)
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m and not in_code:
            if cur["lines"] or cur["title"]:
                sections.append(cur)
            cur = {"title": m.group(2).strip(), "lines": []}
        else:
            cur["lines"].append(line)
    if cur["lines"] or cur["title"]:
        sections.append(cur)
    if len(sections) <= 1 and path.lower().endswith(".txt"):
        # Plain text: treat short standalone lines as headings.
        sections, cur = [], {"title": "", "lines": []}
        for line in lines:
            s = line.strip()
            if s and len(s) <= 60 and not s.endswith((".", ",", ":", ";")) and not cur["lines"] and cur["title"]:
                cur["lines"].append(s)
            elif s and len(s) <= 60 and not s.endswith((".", ",", ":", ";")):
                if cur["lines"] or cur["title"]:
                    sections.append(cur)
                cur = {"title": s, "lines": []}
            elif s:
                cur["lines"].append(s)
        if cur["lines"] or cur["title"]:
            sections.append(cur)
    units = [{"n": i, "title": s["title"], "text": clean_text("\n".join(s["lines"]), False), "notes": ""}
             for i, s in enumerate(sections, 1)]
    return {"kind": "md", "unit_label": "סעיף", "units": units, "visual_order_fixed": False, "warnings": []}


READERS = {".pdf": read_pdf, ".pptx": read_pptx, ".docx": read_docx, ".md": read_markdown, ".txt": read_markdown}


# ---------------------------------------------------------------- cache + cli

def cache_path(cache_dir, path):
    stem = os.path.splitext(os.path.basename(path))[0]
    h = hashlib.sha1(os.path.abspath(path).encode("utf-8")).hexdigest()[:8]
    return os.path.join(cache_dir, f"{stem}.{h}.json")


def extract(path, cache_dir, force=False):
    ext = os.path.splitext(path)[1].lower()
    if ext not in READERS:
        raise ValueError(f"unsupported file type: {path}")
    os.makedirs(cache_dir, exist_ok=True)
    out = cache_path(cache_dir, path)
    mtime = os.path.getmtime(path)
    if not force and os.path.exists(out):
        with open(out, encoding="utf-8") as f:
            cached = json.load(f)
        if cached.get("mtime") == mtime:
            cached["_cached"] = True
            return cached, out
    res = READERS[ext](path)
    res.update({"source": os.path.abspath(path), "basename": os.path.basename(path), "mtime": mtime})
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res, out


def parse_range(spec, n):
    if not spec:
        return range(1, n + 1)
    picks = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            picks.update(range(int(a), int(b) + 1))
        elif part:
            picks.add(int(part))
    return [i for i in range(1, n + 1) if i in picks]


def dump(res, rng=None):
    label = res["unit_label"]
    units = res["units"]
    print(f"## {res['basename']} ({len(units)} {label}ים)")
    if res.get("warnings"):
        for w in res["warnings"]:
            print(f"> אזהרה: {w}")
    for i in parse_range(rng, len(units)):
        u = units[i - 1]
        head = f"### {label} {u['n']}"
        if u["title"]:
            head += f" — {u['title']}"
        print(head)
        print(u["text"] or "(ללא טקסט)")
        if u.get("notes"):
            print(f"\n> הערות מרצה: {u['notes']}")
        print()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--cache-dir", default=".study-cache")
    ap.add_argument("--force", action="store_true", help="re-extract even if cached")
    ap.add_argument("--dump", action="store_true", help="print the units as markdown instead of a summary")
    ap.add_argument("--range", default=None, help="unit range for --dump, e.g. 3-12 or 1,4,9-11")
    ap.add_argument("--keep-niqqud", action="store_true", help="keep Hebrew vowel points (default: strip)")
    args = ap.parse_args()
    global KEEP_NIQQUD
    KEEP_NIQQUD = args.keep_niqqud

    status = 0
    for path in args.files:
        try:
            res, out = extract(path, args.cache_dir, args.force)
        except Exception as e:  # keep going with other files
            print(f"!! {path}: {e}", file=sys.stderr)
            status = 1
            continue
        if args.dump:
            dump(res, args.range)
            continue
        n = len(res["units"])
        empty = sum(1 for u in res["units"] if not u["text"])
        heb = sum(len(HEB.findall(u["text"])) for u in res["units"])
        cached = " (cached)" if res.get("_cached") else ""
        print(f"{res['basename']}: {n} {res['unit_label']}, {empty} empty, {heb} Hebrew chars, "
              f"visual_fix={res['visual_order_fixed']}{cached}")
        print(f"  -> {out}")
        for w in res.get("warnings", []):
            print(f"  ! {w}")
        titles = [f"{u['n']}:{u['title'][:40]}" for u in res["units"][:12] if u["title"]]
        if titles:
            print("  titles: " + " | ".join(titles))
    sys.exit(status)


if __name__ == "__main__":
    main()
