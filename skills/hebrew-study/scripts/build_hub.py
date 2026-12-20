#!/usr/bin/env python3
"""Build study-hub.html from content.json and the bundled template.

Usage: build_hub.py content.json [--out study-hub.html] [--template PATH]

Validates the minimums from references/hub-content-schema.md, then injects the JSON into the
template's `__STUDY_DATA__` placeholder (escaping `</` so the JSON cannot close the script tag)
and `__TITLE__`.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TEMPLATE = os.path.join(HERE, "..", "assets", "hub-template.html")

MINIMUMS = {"concepts": 3, "cards": 8, "quiz": 6, "traps": 2, "feynman": 2}


def validate(data):
    """Returns (errors, warnings). Errors block the build; warnings are printed and should be fixed."""
    errors, warns = [], []
    meta = data.get("meta") or {}
    for k in ("id", "title", "topics", "sources"):
        if not meta.get(k):
            errors.append(f"meta.{k} is missing or empty")
    src_ids, src_units = set(), {}
    for s in meta.get("sources") or []:
        for k in ("id", "label", "unit_label"):
            if not s.get(k):
                errors.append(f"source {s} lacks {k}")
        src_ids.add(s.get("id"))
        if isinstance(s.get("units"), int):
            src_units[s["id"]] = s["units"]
    concept_ids = {c.get("id") for c in data.get("concepts") or []}
    trap_ids = {t.get("id") for t in data.get("traps") or []}
    if not (data.get("mental_model") or {}).get("tldr"):
        errors.append("mental_model.tldr is missing")
    for key, n in MINIMUMS.items():
        items = data.get(key) or []
        if len(items) < n:
            errors.append(f"{key}: {len(items)} items, need at least {n}")
    stages = {q.get("stage") for q in data.get("quiz") or []}
    missing = {1, 2, 3} - stages
    if missing:
        errors.append(f"quiz is missing stage(s) {sorted(missing)}")
    ids = {}
    for key in ("concepts", "cards", "quiz", "traps", "feynman"):
        for item in data.get(key) or []:
            i = item.get("id")
            if not i:
                errors.append(f"an item in {key} has no id")
            elif i in ids:
                errors.append(f"duplicate id {i!r} in {key} and {ids[i]}")
            ids[i] = key
            if key in ("cards", "quiz", "traps"):
                refs = item.get("refs") or []
                if not refs:
                    errors.append(f"{key} item {i!r} has no refs (every item must cite a slide/page)")
                for r in refs:
                    if r.get("source") not in src_ids:
                        errors.append(f"{key} item {i!r} refs unknown source {r.get('source')!r}")
                    elif r.get("source") in src_units and not (1 <= int(r.get("unit", 0)) <= src_units[r["source"]]):
                        errors.append(f"{key} item {i!r} refs {r['source']} unit {r.get('unit')} but that source has "
                                      f"{src_units[r['source']]} units")
            if key in ("cards", "quiz", "feynman") and item.get("concept") and item["concept"] not in concept_ids:
                errors.append(f"{key} item {i!r} points at unknown concept {item['concept']!r}")
            if key == "quiz" and item.get("trap") and item["trap"] not in trap_ids:
                errors.append(f"quiz item {i!r} points at unknown trap {item['trap']!r}")
    for q in data.get("quiz") or []:
        if q.get("stage") == 1:
            opts, ans = q.get("options"), q.get("answer")
            if not isinstance(opts, list) or not isinstance(ans, int):
                errors.append(f"quiz {q.get('id')!r}: stage 1 needs options[] and an integer answer index")
            elif not (0 <= ans < len(opts)):
                errors.append(f"quiz {q.get('id')!r}: answer index {ans} is outside its {len(opts)} options")
        if q.get("stage") == 3 and not q.get("rubric"):
            errors.append(f"quiz {q.get('id')!r}: stage 3 needs a rubric[]")
    # pedagogical balance: warn, do not block
    cards = data.get("cards") or []
    if cards:
        elab = sum(1 for c in cards if c.get("type") in ("why", "compare"))
        if elab * 3 < len(cards):
            warns.append(f"only {elab}/{len(cards)} cards are why/compare; aim for at least a third (elaboration beats recognition)")
    quiz = data.get("quiz") or []
    if quiz:
        by_stage = {s: sum(1 for q in quiz if q.get("stage") == s) for s in (1, 2, 3)}
        if by_stage[1] > len(quiz) * 0.6:
            warns.append(f"stage split {by_stage}: too many recognition items; aim for ~40/35/25")
    tested = {q.get("trap") for q in quiz if q.get("trap")}
    untested = sorted(t for t in trap_ids if t and t not in tested)
    if untested:
        warns.append(f"traps without a quiz item: {', '.join(untested)} (every trap should be tested)")
    covered = {c for c in concept_ids if any(k.get("concept") == c for k in cards)}
    if concept_ids - covered:
        warns.append(f"concepts without flashcards: {', '.join(sorted(concept_ids - covered))}")
    return errors, warns


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content")
    ap.add_argument("--out", default="study-hub.html")
    ap.add_argument("--template", default=DEFAULT_TEMPLATE)
    ap.add_argument("--allow-incomplete", action="store_true", help="build even if validation fails")
    args = ap.parse_args()

    with open(args.content, encoding="utf-8") as f:
        data = json.load(f)
    errors, warns = validate(data)
    # every human-readable string starts with a Hebrew word (same rule as check_hebrew.py)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from check_hebrew import check_json
    heb = []
    check_json(data, "content.json", heb)
    errors += [h.replace("content.json ", "not Hebrew-first at ", 1) for h in heb]
    if errors:
        print("content.json problems:", file=sys.stderr)
        for e in errors:
            print("  - " + e, file=sys.stderr)
        if not args.allow_incomplete:
            sys.exit(1)
    for w in warns:
        print("  ! " + w, file=sys.stderr)
    with open(args.template, encoding="utf-8") as f:
        tpl = f.read()
    if "__STUDY_DATA__" not in tpl or "__TITLE__" not in tpl:
        print("template is missing __STUDY_DATA__ / __TITLE__ placeholders", file=sys.stderr)
        sys.exit(1)
    # Keep the JSON valid while making sure it can never close the <script> or open a comment:
    # "<\/" is a legal JSON escape for "</", and "!" is "!" so "<!--" decodes to "<!--".
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\u0021--")
    title = str(data.get("meta", {}).get("title", "מרכז למידה")).replace("<", "&lt;")
    html = tpl.replace("__TITLE__", title).replace("__STUDY_DATA__", payload)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html)
    counts = {k: len(data.get(k) or []) for k in MINIMUMS}
    print(f"wrote {args.out} ({len(html) // 1024} KB): " + ", ".join(f"{k}={v}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
