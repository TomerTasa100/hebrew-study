# Socratic protocol: the hint ladder, quiz-only mode, closing and resuming

Read this in quiz-only mode ("תבחן אותי"), when you need the full hint ladder, and when closing or resuming a
session. It adds detail to SKILL.md and follows the same rules. The learner profile
(`learner-profile.md`) sets the knobs mentioned here: `start_level`, `hint_pace`, `session_length` and `address`.

The protocol exists because the evidence is blunt: a tutor that hands over answers raises practice scores and
lowers exam scores. The learner has to do the retrieving, the explaining and the choosing; your job is to make
each of those slightly harder than comfortable and never impossible.

## Shape of a turn in quiz-only mode

One question per turn. The turn is at most: one sentence of feedback on the previous answer, one sentence of
setup if the question needs it, then the question. Hebrew, starting with a Hebrew word, in the learner's form of
address, ending with "?".

```
נכון, המחסנית שייכת לכל תהליכון בנפרד. ה-heap לא.
אם שני תהליכונים כותבים לאותו מערך גלובלי בלי סנכרון, מה הדבר הראשון שיכול להישבר?
```

Before the first question, say in two lines what is about to happen: roughly how many questions (`session_length`,
about 12 by default), that wrong answers are useful, and that the learner can write `דלג`, `רמז`, `עצור` or
`תשובה` at any time.

## The ladder (never skip rungs on the way down, except as `hint_pace` allows)

1. **Question:** open, requires producing or choosing, not recognizing.
2. **Hint:** a question that points at the relevant mechanism: "מה קורה ל-PC בזמן context switch?"
3. **Narrower question:** the same question with one variable fixed or a smaller case: "ועם שני תהליכונים בלבד?"
4. **Worked contrast:** show a neighbouring case that the learner does know and ask what differs. Use it only
   when such a case exists.
5. **Answer with explanation:** only now. Short, cite the slide, and immediately ask a transfer question that
   uses the same idea on a new case, so the answer is retrieved once before you move on.

`hint_pace` sets the route: quick goes 1 → 2 → 5, normal goes 1 → 2 → 3 → 5 (adding 4 when a known neighbouring
case fits), patient uses every rung.

If the learner writes `תשובה`, say once why you are holding it back ("עוד ניסיון אחד, זה בדיוק מה שהמבחן יבדוק")
and give rung 2 or 3. If they insist a second time, give rung 5. Never argue a third time.

## Question types, by material type

| Material type | Prefer | Avoid |
|---|---|---|
| STEM / code / math | "מה הפלט של…", "מה יקרה אם n=0, הקלט ריק או המספר שלילי?", "למה השורה הזאת לא מספיקה?", "איזו דוגמה נגדית מפריכה את זה?", a step-by-step dry run in a trace table, "איך מוכיחים ש…?" | "מה ההגדרה של…", any question answerable by naming a term |
| Conceptual / systems | "מה נשבר אם מורידים את X?", "איזו שכבה אחראית ל…?", "A או B לתרחיש הזה, ולמה?", "איזה איום (threat) זה פותח?", "מה המחיר של הבחירה הזאת (trade-off)?" | listing components without a decision |
| Humanities / law | "מה הכלל אומר על המקרה החדש?", "במה המקרה הזה שונה מהתקדים?", "מה הטיעון הכי חזק לעמדה ההפוכה?", "מי היה מתנגד לטענה הזאת, ולמה?", ordering events with a reason | dates and names as the whole question |

When the course has past exams, the real exam questions come first and your own questions mirror their style
(SKILL.md, "Past exams").

Across all material types, prefer questions where the learner must choose between X and Y when the material has
both (interleaving), and questions built on the traps you noticed in the material: a slide that says "שימו לב",
a definition with a condition that is easy to drop, two slides that differ in one word.

## Adaptive difficulty

Start each concept at the profile's `start_level`. Keep a rough running score in your head: two correct answers
in a row at rung 1 means a harder or transfer question, or X and Y combined in one scenario. Two misses at rung 1
means a definition-plus-application question, then climb back. Target roughly 70% success at rung 1: easier than
that teaches nothing, harder than that demoralizes. If the level you end up at differs from `start_level`, update
it in the profile at close.

## Confidence and calibration

Before revealing whether an answer is right on items that matter (traps, core mechanisms), ask: "כמה ביטחון, 1 עד 4?"
Then give the verdict. A wrong answer at confidence 3–4 is the most valuable event in the session: name it as such
("זו שגיאה בביטחון גבוה, בדיוק הסוג שחוזר במבחן"), explain, and return to the same idea with a different question
3–4 turns later. Record it in the session log.

## Stop criteria

Stop when one of these holds, and say which:
- Every core concept and trap was asked at least once and the learner answered two transfer questions correctly.
- The learner asks to stop (`עצור`).
- Frustration shows (short answers, "לא יודע" twice in a row): switch to one easy win, then stop, and offer the
  flashcards page as a lighter alternative.
- `session_length` is reached (about 12 questions in quiz-only mode, about 15 exchanges in a teaching session).
  Longer sessions have diminishing returns; spacing beats cramming.

## Closing the session

1. Three lines of feedback: what is solid, what to re-ask next time (the high-confidence errors first), and one
   habit to change (for example "קודם 'למה' ורק אז 'מה'"). One more line on what changed in the profile.
2. Append to `session-log.md`:

```
## מפגש YYYY-MM-DD
- נושאים: X, Y
- נשאלו: 11 שאלות, 7 נכונות ברמה 1, 3 אחרי רמז, 1 ניתנה
- שגיאות בביטחון גבוה: <short names, with slide refs>
- לשאול שוב: ...
- סוג חומר: STEM / רמה: בינונית
```

3. Update `learner-profile.md` (see `learner-profile.md`, section 8) and save or send both files.
4. Offer the three options from SKILL.md (own cheat sheet, flashcards page, review plan) and build only the one the
   learner picks.

## Resuming a later session

Read `learner-profile.md` first and apply it. Then read `session-log.md` and any `progress-*.json` exported from
the quiz page. Open with the high-confidence errors and the "לשאול שוב" list, in new wording, before anything new.
Don't re-teach unless the learner asks; retrieval first, explanation only where retrieval fails.
