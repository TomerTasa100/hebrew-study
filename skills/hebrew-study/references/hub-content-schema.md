# hub content.json — schema and example

`scripts/build_hub.py` injects this JSON into `assets/hub-template.html` and writes `study-hub.html`.
Claude writes `content.json` after the guide is done, so every item here should mirror something in `guide.md`.
All human-readable strings are Hebrew unless the field name ends in `_en`. Keep code identifiers, acronyms and formulas in English/LaTeX inside the Hebrew strings.

## Conventions

- `refs`: a list of `{"source": "<source id>", "unit": <int>}` pointing at the slide/page/section the item comes from. The hub renders it as `<source label>, <unit_label> <unit>` (for example `מצגת 2, שקף 14`). Every quiz item, card and trap needs at least one ref; it is what makes feedback verifiable.
- Inline math: `$...$` and display math `$$...$$` (KaTeX auto-render). Inline code: backticks. Bold: `**text**`. Line breaks inside a string: `\n` (rendered as a paragraph break). No other markdown.
- `diagram`: Mermaid source or `null`. Keep node labels short and single-script (all Hebrew or all English); mixed labels are brittle in SVG. Use `flowchart RL` when the flow is sequential so it reads right-to-left.
- `id` values are stable strings (`c1`, `k12`, `q3`...). Progress in the browser is keyed by `meta.id` + item id, so do not renumber items when regenerating a hub for the same topic.
- `stage` on quiz items: `1` = זיהוי (multiple choice), `2` = שחזור (short answer, self-graded against the model answer), `3` = יישום (apply/transfer to a new case, self-graded against a rubric). Aim for roughly 40/35/25.
- `type` on cards: `definition`, `why`, `apply`, `compare`. At least a third of cards should be `why`/`compare` (elaboration beats recognition).
- `trap` on a quiz item names the trap it tests, or `null`. Items that test a trap get surfaced first in the next session when answered wrong with high confidence.
- JSON escaping pitfalls: every LaTeX backslash is doubled (`"$\\frac{a}{b}$"`, `"$a \\neq b$"`); a single `\n` inside a formula becomes a newline and breaks it. A bare `$` always starts math, so write currency in words ("50 דולר", "200 ש״ח"), never `$50`.
- Mermaid labels that mix Hebrew and English do render (the template isolates them), but single-script labels are still more predictable; prefer `[תהליכון]` + a legend over `[תהליכון Thread]`.

## Sources: ids, labels and unit counts

`filter.py` writes `selection.json` with `sources[].id` (`p1`, `p2`…), a label guessed from the filename's
number ("מצגת 2", "מסמך 4") and `total_units`. In `content.json` keep the ids, copy `total_units` into `units`
(the builder then rejects refs past the last slide), and set `label` to the way the learner names the file
("מצגת 4", "הספר פרק 4", "סיכום של דנה"). Use the same labels in `guide.md`.

## Shape example (not buildable as is)

The topic (supply and demand) is deliberately not from this skill's test material; it shows shape and tone only.
It has one or two items of each kind, fewer than the minimums under "Required fields", so `build_hub.py` refuses
it as is: a real `content.json` needs at least 3 concepts, 8 cards, 6 quiz items, 2 traps and 2 explain-back
prompts. Its questions use the masculine form; write yours in the learner's form of address (`hebrew-style.md`).

```json
{
  "meta": {
    "id": "micro-supply-demand-2026-11",
    "title": "היצע וביקוש",
    "course": "מבוא למיקרו-כלכלה",
    "topics": ["ביקוש (Demand)", "היצע (Supply)"],
    "generated": "2026-11-04",
    "exam_date": "2026-12-20",
    "sources": [
      {"id": "p2", "label": "מצגת 2", "file": "micro-02-supply-demand.pptx", "unit_label": "שקף", "units": 24}
    ]
  },
  "mental_model": {
    "tldr": "הביקוש אומר כמה היו קונים בכל מחיר, ההיצע אומר כמה היו מוכרים בכל מחיר, ושיווי המשקל הוא המחיר שבו שני המספרים נפגשים. ...",
    "connections": "כל שינוי בשוק הוא או תזוזה *על* עקומה (המחיר השתנה) או תזוזה *של* עקומה (משהו אחר השתנה): ...",
    "diagram": "flowchart RL\n  A[זעזוע היצע] --> B[ההיצע זז שמאלה]\n  B --> C[עודף ביקוש]\n  C --> D[המחיר עולה]"
  },
  "concepts": [
    {
      "id": "c1",
      "name": "ביקוש",
      "name_en": "Demand",
      "intuition": "...",
      "formal": "פונקציית ביקוש ליניארית: $Q_d = a - bP$, כאשר $b > 0$ ...",
      "example": "...",
      "diagram": null,
      "refs": [{"source": "p2", "unit": 5}]
    }
  ],
  "contrast": {
    "headers": ["היבט", "ביקוש", "היצע"],
    "rows": [
      ["מי עומד מאחוריו", "הקונים", "המוכרים"],
      ["שיפוע העקומה", "יורד", "עולה"],
      ["מה מזיז את העקומה", "הכנסה, טעמים, מחירי תחליפים", "עלויות ייצור, טכנולוגיה, מספר המוכרים"]
    ]
  },
  "traps": [
    {
      "id": "t1",
      "title": "עלייה בביקוש היא לא עלייה בכמות המבוקשת",
      "wrong": "כשהמחיר יורד, הביקוש עולה.",
      "right": "כשהמחיר יורד, **הכמות המבוקשת** עולה (תזוזה על העקומה). הביקוש עולה רק כשמשהו שאינו המחיר משתנה (העקומה זזה).",
      "why": "בעברית יומיומית 'ביקוש' ו'כמות מבוקשת' הן אותה מילה; במבחן הן שני דברים שונים.",
      "refs": [{"source": "p2", "unit": 9}]
    }
  ],
  "cards": [
    {"id": "k1", "type": "definition", "concept": "c1", "front": "מה אומר חוק הביקוש?", "back": "...", "refs": [{"source": "p2", "unit": 6}]},
    {"id": "k2", "type": "why", "concept": "c1", "front": "למה עקומת הביקוש יורדת משמאל לימין?", "back": "...", "refs": [{"source": "p2", "unit": 7}]}
  ],
  "quiz": [
    {
      "id": "q1", "stage": 1, "type": "mc", "concept": "c1", "trap": "t1",
      "question": "מחיר הקפה ירד. מה קרה בשוק הקפה?",
      "options": ["הביקוש עלה", "הכמות המבוקשת עלתה", "עקומת הביקוש זזה ימינה", "ההיצע ירד"],
      "answer": 1,
      "explanation": "שינוי במחיר מזיז אותנו על העקומה; הביקוש עצמו לא השתנה.",
      "refs": [{"source": "p2", "unit": 9}]
    },
    {
      "id": "q2", "stage": 2, "type": "short", "concept": "c1", "trap": null,
      "question": "הסבר במשפט אחד מה קורה למחיר שיווי המשקל כשההכנסה של הקונים עולה (מוצר נורמלי).",
      "answer": "עקומת הביקוש זזה ימינה, נוצר עודף ביקוש במחיר הישן, והמחיר עולה עד לשיווי משקל חדש.",
      "explanation": "הנקודה: הכנסה היא גורם שאינו המחיר, ולכן העקומה עצמה זזה.",
      "refs": [{"source": "p2", "unit": 12}]
    },
    {
      "id": "q3", "stage": 3, "type": "apply", "concept": "c1", "trap": null,
      "question": "הממשלה קובעת מחיר מקסימום לדירות שכורות, מתחת למחיר שיווי המשקל. נתח מה יקרה לכמות המבוקשת, לכמות המוצעת ולשוק, ונמק בשלושה שיקולים.",
      "answer": "הכמות המבוקשת עולה, הכמות המוצעת יורדת, נוצר מחסור; בטווח הארוך ההיצע גמיש יותר והמחסור גדל; צפויים תורים, שוק שחור וירידה באיכות.",
      "rubric": ["ציין עודף ביקוש / מחסור", "הבחין בין טווח קצר לארוך", "ציין מנגנון הקצאה חלופי (תור, שוק שחור)", "השתמש ב-$Q_d$ ו-$Q_s$ נכון"],
      "explanation": "...",
      "refs": [{"source": "p2", "unit": 18}]
    }
  ],
  "feynman": [
    {
      "id": "f1", "concept": "c1",
      "prompt": "הסבר לחבר שלא לוקח את הקורס מה ההבדל בין 'הביקוש עלה' ל'הכמות המבוקשת עלתה', בלי להשתמש במילה 'עקומה'.",
      "checklist": ["השתמשת בדוגמה אחת מהחיים", "אמרת מה השתנה בכל מקרה (המחיר או משהו אחר)", "הסברת למה ההבדל משנה למבחן", "לא נזקקת לקרוא שוב במצגת"]
    }
  ]
}
```

## Direction inside the hub

The page sets `dir="rtl"` on every container, so a string that starts with an English token (an option like
`` `RUNNING` ``) still renders right-to-left with the English isolated. The "start every line with a Hebrew word"
rule is for markdown and the terminal, where direction is guessed from the first character; inside
`content.json` prefer Hebrew-first phrasing for readability, but an English-only option is fine.

## Required fields

`meta.id`, `meta.title`, `meta.topics`, `meta.sources[*].{id,label,unit_label}`, `mental_model.tldr`, at least 3 `concepts`, at least 8 `cards`, at least 6 `quiz` items with all three stages present, at least 2 `traps`, at least 2 `feynman` prompts. `build_hub.py` checks these and refuses to build an empty hub.

## Progress export

The hub's "ייצוא התקדמות" button downloads `progress-<meta.id>.json`:

```json
{
  "hub": "<meta.id>",
  "exported": "<iso datetime>",
  "cards": {"k1": {"difficulty": 5.2, "stability": 3.1, "due": "<iso>", "reps": 4, "lapses": 1, "correct_days": ["2026-11-04", "2026-11-06"]}},
  "quiz": {"q1": [{"date": "<iso>", "correct": true, "confidence": 3}]},
  "feynman": {"f1": {"checked": [true, true, false, true], "text": "..."}},
  "calibration": {"high_conf_wrong": ["q4"], "low_conf_right": ["q2"]}
}
```

Claude reads it at the start of a follow-up session to pick what to re-ask (high-confidence errors first) and to update `review-plan.md`.
