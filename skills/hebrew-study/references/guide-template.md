# guide.md — structure and exemplars

The guide is the optional written reference, built only when the learner asks for it ("מדריך מלא"). It is read
once, carefully, and then put aside in favour of questions: the chat tutor and the quiz page. So it should be dense, visual where a mechanism needs it, and traceable: every section
cites the slide or page it came from, so the learner can check and so you cannot drift into generic textbook
content. Before writing, read `hebrew-style.md`, and follow the learner profile: their form of address, `visuals`
(diagram density), `examples` (example before or after the rule) and `terms`. Target length: 600–1200 words per topic, plus diagrams and tables.

Every heading, line and table cell of the guide starts with a Hebrew word, including concept names: "המנעול
(Mutex)", not "Mutex". Run `scripts/check_hebrew.py guide.md` before sending it and fix whatever it flags.

## Self-check before you write

Would this guide look different if the slides had been different? If you cannot point to the specific slide that
produced each section, you are writing a template, not a guide. Go back to `selected.md`.

## Structure (use these headings, in this order)

```markdown
# מדריך למידה: <נושא X בעברית> ו-<נושא Y בעברית>
מקורות: מצגת 1 (שקפים 3–14), מצגת 2 (שקפים 1–9) · סוג חומר: מערכות / STEM / משפטים · רמה: <לפי שאלת הניחוש והפרופיל>

## התמונה הגדולה
<!-- 3-5 sentences: what problem X and Y solve, how they relate, the one sentence to remember. Then one Mermaid
diagram of the whole mechanism (Hebrew-only labels) with a one-line Hebrew legend under it. -->

## מושגי מפתח (הגדרות קצרות לפני המכניזם)
<!-- 3-6 terms, one line each, Hebrew term first: "המנעול (Mutex): הגדרה של שורה". Names before mechanism. -->

## המושג: <שם המושג בעברית> (<English>)
**אינטואיציה.** <!-- plain-language explanation, one analogy at most -->
**הגדרה.** <!-- the formal definition as the course states it, formulas in display math -->
**דוגמה.** <!-- a worked example from the slides, or a dry run / trace table / case application -->
<!-- optional Mermaid diagram directly under the paragraph it illustrates -->
> מקור: מצגת 1, שקף 7

## המושג: <המושג הבא> ...

## ההבדל בין <X בעברית> ל-<Y בעברית>: איפה מתבלבלים
| היבט | <X בעברית> | <Y בעברית> |
|---|---|---|
<!-- 4-8 rows, only the dimensions on which they are actually confused; every cell starts with a Hebrew word -->
<!-- then 2-3 sentences on when to pick which -->

## מוקשים נפוצים
### <כותרת המוקש, כטענה בעברית>
- **הטענה השגויה:** ...
- **מה נכון:** ...
- **למה זה מבלבל:** ... · מקור: מצגת 2, שקף 11
<!-- 3-6 traps, as bullets so the three lines do not merge into one paragraph. Sources of traps: a slide that says
"שימו לב", a definition with a condition that is easy to drop, two slides that look identical but differ in one
word, a formula whose variable is often confused, an example that violates the naive rule. -->

## איך ללמוד את זה (לא לקרוא שוב)
<!-- 4 bullets: open the quiz page, do today's flashcards, take the stage-1 quiz, then explain concept 1 out loud
to an empty chair. One sentence on why rereading feels good and does little. -->
```

## Diagrams

- One per mechanism that has moving parts (state machines, pipelines, layered architectures, cause→effect
  chains, timelines). None for lists of properties; a table does that better.
- Short, single-script labels. `flowchart RL` for sequences (reads right to left), `TD` for hierarchies,
  `stateDiagram-v2` for state machines, `sequenceDiagram` for protocols.
- Legend line under each diagram in Hebrew: "הקריאה: מימין לשמאל; חץ מקווקו = מעבר נדיר".

```mermaid
flowchart RL
  A[זעזוע היצע] --> B[עקומת ההיצע זזה שמאלה]
  B --> C[עודף ביקוש במחיר הישן]
  C --> D[המחיר עולה]
  D --> E[הכמות המבוקשת יורדת]
```
הקריאה: מימין לשמאל; כל חץ הוא "ולכן".

## Domain adaptations

- **STEM / code / math:** the דוגמה block is a dry run or a derivation. Use a trace table (`| צעד | משתנה | ערך |`)
  for loops and recursion; show the base case and one edge case. Formulas in `$$ $$` display math, variables
  defined in a line under the formula.
- **Conceptual / systems:** the דוגמה block is a scenario ("בקשה אחת עוברת דרך…") followed by "מה נשבר אם".
  Add a trade-off table (יתרון / חיסרון / מתי) for any design choice the slides present.
- **Humanities / law:** the דוגמה block is a case or a text applied to the rule. Add a timeline (Mermaid
  `timeline` or a table) and an argument map: טענה → תמיכה → התנגדות → תשובה. Traps are usually "the exception the
  slide mentions in one line".

## Exemplar paragraph (tone to aim for; the topic is deliberately not from this skill's test material)

> **אינטואיציה.** עקומת הביקוש עונה על שאלה אחת: "במחיר הזה, כמה היו קונים?" כשהמחיר משתנה, זזים *על* העקומה.
> כשמשהו אחר משתנה, למשל ההכנסה של הקונים, העקומה *עצמה* זזה. זה ההבדל בין "הכמות המבוקשת גדלה" ל"הביקוש גדל",
> והמבחן אוהב לבדוק אותו.
> מקור: מצגת 2, שקף 9

The examples in this file and in `hub-content-schema.md` show format and tone only. Their facts are not course
material: even if the learner's course covers the same topic, every sentence in your output is re-derived from
the learner's own slides, in your own words, with its own citation.
