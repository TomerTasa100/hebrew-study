#!/usr/bin/env python3
"""Select the slides/sections relevant to the requested topics from extracted JSON.

Usage:
  filter.py --cache-dir .study-cache --topics "תהליך" "Thread" [--files 1-3] [--terms-file terms.json]
            [--roles lecture practice summary] [--out selection.json] [--dump-out selected.md]
            [--min-score 0.2] [--context 1]
  filter.py --cache-dir .study-cache --list

Every source gets a role from its filename and folder names: lecture (הרצאה, מצגת, lecture, slides),
practice (תרגול, תרגיל, exercise, homework), exam (מבחן, בחינה, מועד, בוחן, exam, midterm, quiz), summary
(סיכום, summary, notes) or doc, plus a solution flag (פתרון, solution). Labels follow the role:
"מצגת 3", "תרגול 2", "מבחן 2023 מועד א", "פתרון מבחן 2023 מועד א". --roles keeps only some roles, so the
teaching material and the past exams can be selected separately. --list prints the course map and exits.

--files picks sources by the number in their filename ("מצגות 1-3" -> "1-3" matches lecture-1.pptx ...
lecture-3.pptx), falling back to position in natural order when filenames carry no number, or by a name
substring ("os-04"). Without it, every extracted file is a candidate. The printed list shows both.
--terms-file is a JSON object {topic: [synonym, ...]} that Claude writes when the topic has other names
in the material (English term, abbreviation, inflections). Scoring is tolerant to Hebrew prefixes
(ה/ו/ב/ל/מ/ש/כ) but not to suffixes, so add plural/possessive forms there when they matter.

Writes selection.json (what was picked and why) and selected.md (the full text of the picked units,
ready to read) and prints a coverage summary.
"""
import argparse
import glob
import json
import math
import os
import re
import sys

HEB_LETTER = r"א-ת"


def natural_key(name):
    nums = re.findall(r"\d+", name)
    return (int(nums[0]) if nums else 10 ** 9, name.lower())


def file_number(name):
    """The lecture number as it appears in the filename ("os-04-process.pdf" -> 4), or None."""
    nums = re.findall(r"\d+", os.path.splitext(name)[0])
    return int(nums[0]) if nums else None


ROLE_PATTERNS = [
    ("exam", r"מבחן|מבחנים|בחינה|בחינות|מועד|בוחן|exam|moed|midterm|final|quiz"),
    ("practice", r"תרגול|תרגולים|תרגיל|תרגילים|תרגולת|tirgul|targil|exercise|recitation|homework|\bhw|\bex\d|\bps\d|problem.?set"),
    ("summary", r"סיכום|סיכומים|summary|summaries|\bnotes|cheat"),
    ("lecture", r"הרצאה|הרצאות|מצגת|מצגות|lecture|\blec|slides"),
]
SOLUTION = r"פתרון|פתרונות|solution|\bsol\b|answers|תשובות"
MOED = {"a": "א", "b": "ב", "c": "ג", "א": "א", "ב": "ב", "ג": "ג"}


def detect_role(path, basename, unit_label):
    """Role from the filename first, then from up to two parent folder names."""
    parts = [os.path.splitext(basename)[0]]
    if path:
        parent = os.path.dirname(path)
        for _ in range(2):
            parent, name = os.path.split(parent)
            if name:
                parts.append(name)
    solution = any(re.search(SOLUTION, p, re.IGNORECASE) for p in parts)
    for p in parts:
        for role, pat in ROLE_PATTERNS:
            if re.search(pat, p, re.IGNORECASE):
                return role, solution
    return ("lecture" if unit_label == "שקף" else "doc"), solution


def exam_label(basename):
    stem = os.path.splitext(basename)[0]
    year = re.search(r"(?<!\d)(19|20)\d{2}(?!\d)", stem)
    moed = re.search(r"(?:מועד|moed)[\s_\-]*([אבגabc])(?![a-z])", stem, re.IGNORECASE) or \
        (re.search(r"(?<=\d)[\s_\-]*([abcאבג])(?![a-z])", stem[year.end():] if year else "", re.IGNORECASE) if year else None)
    bits = ["מבחן"]
    if year:
        bits.append(year.group(0))
    if moed:
        bits.append("מועד " + MOED[moed.group(1).lower()])
    return " ".join(bits) if len(bits) > 1 else None


def load_sources(cache_dir):
    files = sorted(glob.glob(os.path.join(cache_dir, "*.json")))
    srcs = []
    for f in files:
        with open(f, encoding="utf-8") as fh:
            d = json.load(fh)
        if "units" not in d:
            continue
        d["_cache_file"] = f
        srcs.append(d)
    srcs.sort(key=lambda d: natural_key(d["basename"]))
    for i, d in enumerate(srcs, 1):
        d["_idx"] = i
        d["_id"] = f"p{i}"
        d["_num"] = file_number(d["basename"])
        d["_role"], d["_solution"] = detect_role(d.get("source"), d["basename"], d["unit_label"])
        # Label by role and by the number in the filename when there is one (that is how the learner
        # refers to it), else by position. Claude may still rename labels to the learner's own words.
        num = d["_num"] if d["_num"] is not None else i
        if d["_role"] == "exam":
            label = exam_label(d["basename"]) or f"מבחן {num}"
        else:
            kind = {"practice": "תרגול", "summary": "סיכום", "lecture": "מצגת"}.get(
                d["_role"], "מצגת" if d["unit_label"] == "שקף" else "מסמך")
            label = f"{kind} {num}"
        d["_label"] = ("פתרון " if d["_solution"] else "") + label
    seen = {}
    for d in srcs:  # keep labels unique, so every citation points at one file
        seen[d["_label"]] = seen.get(d["_label"], 0) + 1
        if seen[d["_label"]] > 1:
            d["_label"] += f" ({seen[d['_label']]})"
    return srcs


def pick_files(srcs, spec):
    if not spec:
        return srcs
    picked = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if re.fullmatch(r"\d+-\d+", part):
            a, b = (int(x) for x in part.split("-"))
            # a number range matches the number in the filename first ("מצגות 1-3"), else the position
            by_num = [s for s in srcs if s["_num"] is not None and a <= s["_num"] <= b]
            picked += by_num or [s for s in srcs if a <= s["_idx"] <= b]
        elif part.isdigit():
            n = int(part)
            by_num = [s for s in srcs if s["_num"] == n]
            picked += by_num or [s for s in srcs if s["_idx"] == n]
        else:
            picked += [s for s in srcs if part.lower() in s["basename"].lower()]
    seen, out = set(), []
    for s in picked:
        if s["_idx"] not in seen:
            seen.add(s["_idx"])
            out.append(s)
    return out


FINAL_MAP = str.maketrans("ךםןףץ", "כמנפצ")
# written in final-normalised form, because the word is normalised before the suffix is stripped
PLURAL_SUFFIXES = tuple(s.translate(FINAL_MAP) for s in ("יים", "ים", "ות", "ה", "ת"))


def hebrew_stem(word):
    """Crude stem: normalise final letters and drop a plural/feminine suffix when the stem stays long enough.
    "תהליכים" -> "תהליכ", "מחסניות" -> "מחסני", "מחסנית" -> "מחסני" (so both forms meet)."""
    w = word.translate(FINAL_MAP)
    for suf in PLURAL_SUFFIXES:
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


def term_regex(term):
    t = term.strip()
    if not t:
        return None
    if re.search(f"[{HEB_LETTER}]", t):
        # Hebrew: match the stem with optional prefix letters (ו/ב/ל/מ/ש/כ/ה) and up to four suffix letters,
        # on text whose final letters were normalised. "תהליך" then matches תהליכים, התהליך, תהליכון.
        words = [hebrew_stem(w) for w in re.split(r"\s+", t.translate(FINAL_MAP)) if w]
        stem = r"\s+".join(re.escape(w) for w in words)
        return re.compile(f"(?<![{HEB_LETTER}])[ובלמשכה]{{0,2}}{stem}[{HEB_LETTER}]{{0,4}}(?![{HEB_LETTER}])")
    esc = re.escape(t)
    return re.compile(rf"(?<![A-Za-z0-9]){esc}(?![A-Za-z0-9])", re.IGNORECASE)


def build_terms(topics, terms_file):
    extra = {}
    if terms_file:
        with open(terms_file, encoding="utf-8") as f:
            extra = json.load(f)
    table = {}
    for topic in topics:
        words = [w for w in re.split(r"[\s/,()\-–]+", topic) if len(w) > 1]
        syns = [topic] + words + list(extra.get(topic, []))
        regs = [r for r in (term_regex(s) for s in dict.fromkeys(syns)) if r]
        table[topic] = regs
    return table


def score_unit(unit, terms):
    text = (unit.get("text", "") + "\n" + unit.get("notes", "")).translate(FINAL_MAP)
    title = unit.get("title", "").translate(FINAL_MAP)
    hits = {}
    for topic, regs in terms.items():
        n = 0
        for r in regs:
            n += len(r.findall(text)) + 3 * len(r.findall(title))
        if n:
            hits[topic] = n
    words = max(len(text.split()), 1)
    raw = sum(hits.values())
    return raw / math.sqrt(words + 20), hits


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache-dir", default=".study-cache")
    ap.add_argument("--topics", nargs="+", default=None)
    ap.add_argument("--files", default=None)
    ap.add_argument("--roles", nargs="+", default=None, choices=["lecture", "practice", "summary", "exam", "doc"],
                    help="keep only sources with these roles (default: all)")
    ap.add_argument("--list", action="store_true", help="print the course map (role, label, file) and exit")
    ap.add_argument("--terms-file", default=None)
    ap.add_argument("--out", default="selection.json")
    ap.add_argument("--dump-out", default="selected.md")
    ap.add_argument("--min-score", type=float, default=0.2, help="fraction of the best unit's score")
    ap.add_argument("--context", type=int, default=1, help="also keep N neighbours around each hit")
    args = ap.parse_args()

    srcs = load_sources(args.cache_dir)
    if not srcs:
        print(f"no extracted files in {args.cache_dir}; run extract.py first", file=sys.stderr)
        sys.exit(1)
    if args.list:
        order = ["lecture", "practice", "summary", "exam", "doc"]
        print("course map:")
        for role in order:
            group = [s for s in srcs if s["_role"] == role]
            if group:
                print(f"  {role} ({len(group)}):")
                for s in group:
                    print(f"    {s['_label']:<28} {s['basename']}  [{len(s['units'])} {s['unit_label']}]")
        return
    if not args.topics:
        ap.error("--topics is required unless --list is given")
    if args.roles:
        srcs = [s for s in srcs if s["_role"] in args.roles]
        if not srcs:
            print(f"no sources with role(s) {', '.join(args.roles)}; run with --list to see the roles", file=sys.stderr)
            sys.exit(3)
    chosen = pick_files(srcs, args.files)
    if not chosen:
        print(f"--files {args.files!r} matched nothing. Available:", file=sys.stderr)
        for s in srcs:
            print(f"  {s['_idx']}: {s['basename']}", file=sys.stderr)
        sys.exit(1)
    terms = build_terms(args.topics, args.terms_file)

    scored = []
    for s in chosen:
        for u in s["units"]:
            sc, hits = score_unit(u, terms)
            scored.append({"src": s, "unit": u, "score": sc, "hits": hits})
    best = max((x["score"] for x in scored), default=0)
    if best == 0:
        print("no unit mentions the topics; check spelling or add synonyms with --terms-file", file=sys.stderr)
        for s in chosen:
            titles = [f"{u['n']}:{u['title'][:30]}" for u in s["units"] if u["title"]][:15]
            print(f"  {s['_label']} {s['basename']}: " + " | ".join(titles), file=sys.stderr)
        sys.exit(2)
    # Threshold per source: a dense slide and a long book page have different natural scores,
    # so each file is judged against its own best unit.
    best_per_src = {}
    for x in scored:
        idx = x["src"]["_idx"]
        best_per_src[idx] = max(best_per_src.get(idx, 0), x["score"])
    threshold = best * args.min_score

    selected = set()
    by_key = {}
    for x in scored:
        key = (x["src"]["_idx"], x["unit"]["n"])
        by_key[key] = x
        if x["hits"] and x["score"] >= best_per_src[key[0]] * args.min_score:
            selected.add(key)
    # neighbours: a topic usually spans consecutive slides
    for idx, n in list(selected):
        for d in range(1, args.context + 1):
            for nn in (n - d, n + d):
                k = (idx, nn)
                if k in by_key and by_key[k]["unit"].get("text"):
                    selected.add(k)

    picked = sorted(selected)
    units_out, coverage = [], {t: 0 for t in args.topics}
    lines = [f"# חומר נבחר: {', '.join(args.topics)}", ""]
    for key in picked:
        x = by_key[key]
        s, u = x["src"], x["unit"]
        for t in x["hits"]:
            coverage[t] += 1
        units_out.append({"source_id": s["_id"], "source_label": s["_label"], "file": s["basename"],
                          "unit_label": s["unit_label"], "n": u["n"], "title": u["title"],
                          "score": round(x["score"], 3), "topics_hit": sorted(x["hits"], key=lambda t: -x["hits"][t])})
        tag = f" [{', '.join(x['hits'])}]" if x["hits"] else " [הקשר]"
        head = f"## {s['_label']} ({s['basename']}) — {s['unit_label']} {u['n']}"
        if u["title"]:
            head += f" — {u['title']}"
        lines.append(head + tag)
        lines.append(u["text"] or "(ללא טקסט)")
        if u.get("notes"):
            lines.append(f"\n> הערות מרצה: {u['notes']}")
        lines.append("")

    sel = {"topics": args.topics,
           "sources": [{"id": s["_id"], "label": s["_label"], "file": s["basename"], "unit_label": s["unit_label"],
                        "role": s["_role"], "solution": s["_solution"],
                        "total_units": len(s["units"]), "path": s.get("source")} for s in chosen],
           "units": units_out, "coverage": coverage, "threshold": round(threshold, 3)}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(sel, f, ensure_ascii=False, indent=1)
    with open(args.dump_out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    total = sum(len(s["units"]) for s in chosen)
    print(f"selected {len(picked)} of {total} units from {len(chosen)} file(s) -> {args.out}, {args.dump_out}")
    for s in chosen:
        ns = [str(k[1]) for k in picked if k[0] == s["_idx"]]
        print(f"  {s['_label']} {s['basename']} ({s['unit_label']}): {', '.join(ns) if ns else '-'}")
    for t, c in coverage.items():
        flag = "" if c >= 2 else "   <-- weak coverage: check synonyms or the file range"
        per_file = []
        for s in chosen:
            n = sum(1 for k in picked if k[0] == s["_idx"] and t in by_key[k]["hits"])
            if n == 0:
                per_file.append(s["_label"])
        note = f" (absent from: {', '.join(per_file)})" if per_file and c else ""
        print(f"  topic {t!r}: {c} unit(s){flag}{note}")


if __name__ == "__main__":
    main()
