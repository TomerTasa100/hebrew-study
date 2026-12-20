#!/usr/bin/env python3
"""Check that every line the learner reads starts with a Hebrew word.

Usage:
  check_hebrew.py FILE [FILE ...]           # .md .txt .json .html .svg .mmd
  check_hebrew.py --stdin [--format md]     # check a draft message piped in

A line passes when, after its markup (heading #, list marker, quote >, bold/italic, table pipes, opening
quotes or brackets) is stripped, its first letter is Hebrew. It fails when it starts with an English
letter, a digit or inline code. Every table cell is checked the same way. Cells and lines with no letters at all
(a date, a number, a dash) pass, because they hold no sentence.

Skipped: fenced code blocks (``` or ~~~) except Mermaid, whose labels are checked; YAML front matter; HTML
comments; image-only and link-only lines whose visible text is Hebrew; <script>, <style>, <code> and <pre> in
HTML and SVG. In content.json, ids, refs, file names, dates, numbers and fields ending in _en are skipped.

Exit code 0 when everything passes, 1 when there are problems (each printed with its file and line).
"""
import argparse
import html.parser
import json
import re
import sys

HEB = re.compile(r"[א-ת]")
LETTER = re.compile(r"[A-Za-zא-ת]")
# markup that may sit before the first word without changing the reading direction
LEAD = re.compile(r"^(?:\s|#{1,6}\s|>\s?|[-*+]\s|\d+[.)]\s|\*\*|__|\*|_|~~|[\"'״׳„“”‘’«»(\[{•·–—:]|\\\()+")
MERMAID_LABEL = re.compile(r"\[\s*\"?([^\]\"]+)\"?\s*\]|\(\s*\"?([^)\"]+)\"?\s*\)|\{\s*\"?([^}\"]+)\"?\s*\}|\|\s*([^|]+?)\s*\|")
MD_IMAGE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
MD_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
HTML_TAG = re.compile(r"<[^>]+>")


def first_problem(text):
    """None when the text passes, else a short description of how it starts."""
    t = MD_IMAGE.sub(lambda m: m.group(1), text)
    t = MD_LINK.sub(lambda m: m.group(1), t)
    t = HTML_TAG.sub("", t).strip()
    if not LETTER.search(t):
        return None
    if t.startswith("`"):
        return "starts with inline code"
    t = LEAD.sub("", t)
    if t.startswith("`"):
        return "starts with inline code"
    m = re.search(r"[A-Za-zא-ת0-9]", t)
    if not m:
        return None
    c = m.group(0)
    if HEB.match(c):
        return None
    word = re.match(r"\S+", t[m.start():]).group(0)
    return ("starts with a digit" if c.isdigit() else "starts with English") + f": {word[:24]!r}"


def check_markdown(text, name, problems):
    lines = text.splitlines()
    fence, fence_lang = None, ""
    in_front = lines[:1] == ["---"]
    in_comment = False
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if in_front:
            if i > 1 and s == "---":
                in_front = False
            continue
        if in_comment:
            in_comment = "-->" not in s
            continue
        if s.startswith("<!--"):
            in_comment = "-->" not in s
            continue
        m = re.match(r"^(```|~~~)\s*([\w-]*)", s)
        if m and fence is None:
            fence, fence_lang = m.group(1), m.group(2).lower()
            continue
        if fence is not None:
            if s.startswith(fence):
                fence = None
                continue
            if fence_lang == "mermaid":
                check_mermaid_line(s, name, i, problems)
            continue
        if not s or re.fullmatch(r"\|?[\s:|-]+\|?", s):
            continue
        if s.startswith("|") or (s.count("|") >= 2 and not s.startswith(("-", "*"))):
            for cell in re.split(r"(?<!\\)\|", s.strip("|")):
                p = first_problem(cell)
                if p:
                    problems.append(f"{name}:{i}: table cell {p}")
            continue
        p = first_problem(s)
        if p:
            problems.append(f"{name}:{i}: {p}")


def check_mermaid_line(s, name, i, problems):
    if re.match(r"^(flowchart|graph|sequenceDiagram|stateDiagram|classDiagram|timeline|gantt|erDiagram)", s):
        return
    for m in MERMAID_LABEL.finditer(s):
        label = next(g for g in m.groups() if g)
        p = first_problem(label)
        if p:
            problems.append(f"{name}:{i}: diagram label {p}")


class TextCollector(html.parser.HTMLParser):
    SKIP = {"script", "style", "code", "pre", "kbd", "samp"}

    def __init__(self):
        super().__init__()
        self.depth = 0
        self.items = []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.depth += 1
        for k, v in attrs:
            if k in ("alt", "title", "aria-label") and v:
                self.items.append((self.getpos()[0], v))

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.depth:
            self.depth -= 1

    def handle_data(self, data):
        if not self.depth and data.strip():
            for part in data.splitlines():
                if part.strip():
                    self.items.append((self.getpos()[0], part.strip()))


def check_html(text, name, problems):
    c = TextCollector()
    c.feed(text)
    for line, t in c.items:
        p = first_problem(t)
        if p:
            problems.append(f"{name}:{line}: text {p}")


SKIP_KEYS = {"id", "source", "file", "generated", "exam_date", "type", "concept", "trap", "stage", "answer",
             "unit", "units", "refs", "unit_label", "label_en"}


def check_json(obj, name, problems, path="$"):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in SKIP_KEYS or k.endswith("_en"):
                continue
            if k == "diagram" and isinstance(v, str):
                for j, line in enumerate(v.splitlines(), 1):
                    check_mermaid_line(line.strip(), f"{name} {path}.{k}", j, problems)
                continue
            check_json(v, name, problems, f"{path}.{k}")
    elif isinstance(obj, list):
        for j, v in enumerate(obj):
            check_json(v, name, problems, f"{path}[{j}]")
    elif isinstance(obj, str):
        for part in obj.split("\n"):
            p = first_problem(part)
            if p:
                problems.append(f"{name} {path}: {p}")


def check(text, name, fmt):
    problems = []
    if fmt == "json":
        check_json(json.loads(text), name, problems)
    elif fmt in ("html", "svg"):
        check_html(text, name, problems)
    elif fmt == "mmd":
        for i, line in enumerate(text.splitlines(), 1):
            check_mermaid_line(line.strip(), name, i, problems)
    else:
        check_markdown(text, name, problems)
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--stdin", action="store_true")
    ap.add_argument("--format", default="md", choices=["md", "json", "html", "svg", "mmd"])
    args = ap.parse_args()
    problems = []
    if args.stdin:
        problems += check(sys.stdin.read(), "<stdin>", args.format)
    for f in args.files:
        ext = f.rsplit(".", 1)[-1].lower()
        fmt = {"json": "json", "html": "html", "htm": "html", "svg": "svg", "mmd": "mmd"}.get(ext, "md")
        try:
            with open(f, encoding="utf-8") as fh:
                problems += check(fh.read(), f, fmt)
        except (OSError, UnicodeDecodeError) as e:
            print(f"{f}: cannot read ({e.__class__.__name__})", file=sys.stderr)
            sys.exit(2)
    if not args.stdin and not args.files:
        ap.error("give files or --stdin")
    for p in problems:
        print(p)
    print(f"{'OK' if not problems else 'FAIL'}: {len(problems)} line(s) do not start with a Hebrew word")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
