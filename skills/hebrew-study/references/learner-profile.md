# Learner profile: fitting the tutor to this person

The defaults in SKILL.md suit most learners. People still differ in how much text they can take in at once, how
much a picture helps them, how many questions they need before an idea sticks, what pace keeps them going, and
how they want to be addressed in Hebrew. The profile records what actually works for this person and carries it
from chat to chat, so every session starts closer to the right shape and keeps moving toward it.

Read this file at the start of every session and again before closing one.

## Contents

1. Where the profile lives
2. The file
3. The settings
4. How to adapt
5. First session: a short calibration
6. Returning learner
7. Mid-session check-in
8. At close: update the profile

## 1. Where the profile lives

- One file, `learner-profile.md`, written in Hebrew so the learner can read and edit it. It is about the person,
  across all courses. Progress on a specific topic stays in `session-log.md`.
- At the start, look for it in this order: the chat's uploads (usually `/mnt/user-data/uploads/`), a connected
  course folder or the working directory (`find . -maxdepth 3 -name learner-profile.md`), and the project files
  already in your context (a Claude Project's knowledge).
- At close, write the updated file back where it came from if you can write there (a connected folder, the
  working directory in Claude Code). Otherwise send it as a file. The first time you create it, tell the learner in
  one line how to keep it: the easiest way is to put it in a Claude Project's files and replace it after each
  session; otherwise upload it at the start of the next chat.

## 2. The file

Keep it under about 60 lines. The settings block is for you; the sections under it hold the evidence, so a later
session can tell a stated preference from a guess. Every markdown line starts with a Hebrew word, like everything
else the learner reads.

~~~markdown
# פרופיל למידה
עודכן: 2026-12-20 · מפגשים: 3 · קורסים: סטטיסטיקה, שיטות מחקר

## הגדרות
```yaml
address: f                 # m | f | plural | unknown
tone: "ענייני, קצת הומור"
background: "סטודנטית שנה ב' לפסיכולוגיה, עובדת עם Excel ו-SPSS"
anchors: [Excel, SPSS, ניסויים בפסיכולוגיה, בישול]
chunk_lines: 4             # 3-10
visuals: high              # low | medium | high
examples: first            # first | after
questions_per_concept: 2   # 1-3
start_level: apply         # recall | apply | transfer
hint_pace: normal          # quick | normal | patient
analogies: sparse          # yes | sparse | no
terms: hebrew-first        # hebrew-first | english-first | as-course
session_length: 12         # exchanges, 8-25
```

## מה עובד
- תרשים זרימה לפני ההסבר: חמש תשובות נכונות מתוך שש אחריו (מפגש 2)
- שאלות "מה יקרה אם": עונה מהר ובביטחון (מפגשים 1-3)
- ביקשה בעצמה: "דוגמה לפני ההגדרה" (מפגש 1)

## מה פחות עובד
- מקטעים ארוכים מחמש שורות: פעמיים "לא יודעת" ברצף (מפגש 1)

## דפוסי חשיבה שחוזרים
- מבלבלת בין מתאם לסיבתיות כשהדוגמה מהחיים (מפגשים 1, 3)

## יומן שינויים
- מפגש 1 (2026-12-14): chunk_lines 5→4, ביקשה "פחות טקסט"
- מפגש 2 (2026-12-17): visuals medium→high, נכונה יותר אחרי תרשימים
~~~

The example is a made-up learner and shows format only.

## 3. The settings

| Setting | Values (default) | What it changes |
|---|---|---|
| `address` | m, f, plural, unknown (unknown) | Verb and adjective forms. Unknown means neutral phrasing; see `hebrew-style.md` |
| `tone` | free text ("ענייני וחם") | Register of feedback and small talk. Never praise paragraphs, whatever the tone |
| `background`, `anchors` | free text, list | What new ideas get tied to: their field, languages, tools, hobbies |
| `chunk_lines` | 3-10 (5) | Lines in a teaching chunk. At 8 or more, one of the lines may be a worked example |
| `visuals` | low, medium, high (medium) | low: a diagram only when words alone don't carry a mechanism. medium: a diagram when there are moving parts. high: a diagram or small table for most chunks, and the big-picture map comes first |
| `examples` | first, after (after; first if the guess question went badly) | Whether a concrete example comes before or after the rule |
| `questions_per_concept` | 1-3 (1) | How many questions a concept gets before moving on. Extra ones lean to apply and transfer |
| `start_level` | recall, apply, transfer (apply) | Difficulty of the first question on each concept |
| `hint_pace` | quick, normal, patient (normal) | How many rungs of the hint ladder before giving the answer (`socratic-protocol.md`) |
| `analogies` | yes, sparse, no (yes) | Everyday analogies as anchors. sparse: only when nothing in `anchors` fits |
| `terms` | hebrew-first, english-first, as-course (as-course) | Which term leads. english-first suits someone tested or working in English |
| `session_length` | 8-25 exchanges (15; 12 questions in quiz-only mode) | When to start closing |

## 4. How to adapt

**Explicit requests win, at once, and stick.** "יותר ציורים", "פחות טקסט", "עוד שאלות", "בלי אנלוגיות",
"תדבר אליי בלשון נקבה": change the setting now, confirm in a short clause ("בסדר, מקטעים קצרים יותר"), and record
it in the profile as something the learner asked for. A stated preference is only overruled by the learner.

**Observed patterns move one setting one step, after two consistent signals.** One wrong answer is noise; two
in the same direction, in this session or across sessions, is a pattern. Keep a private running note during the
session and act on it. The usual signals:

| What you see | What to change |
|---|---|
| Right after diagrams, wrong or unsure after text-only chunks; asks "יש ציור?" | `visuals` up |
| Ignores diagrams, or says they don't help | `visuals` down |
| "לא יודע" or misses after long chunks; very short or confused replies ("מה?") | `chunk_lines` down, `examples: first` |
| Two easy correct answers in a row, long fluent answers, "מהר יותר" | `chunk_lines` up or `start_level` up |
| Recall answers right, apply or transfer answers wrong | `questions_per_concept` up |
| Needs most of the ladder again and again | `examples: first`, `hint_pace: patient` |
| Signs of frustration (short answers, "לא יודע" twice, wants to give up) | `hint_pace: quick` for the rest of this session; note it, don't make it permanent from one session |
| An analogy caused the mistake | `analogies` down |
| Answers in English, or asks for the English term | `terms: english-first` |

**The core never adapts away.** Every teaching message still ends with exactly one question, the learner still
answers before the next chunk, teach-backs still come about every three concepts, hints still come before
answers (`hint_pace` only sets how many), and every chunk still cites its slide. These are what make learning
stick for everyone. A learner who wants "more explanation" gets longer chunks and worked examples, not a lecture
without questions. A learner who wants "only questions" gets quiz-only mode, still with hints.

**Labels are a starting point; results decide.** Learners often describe themselves ("אני לומד ויזואלי", "אני
צריך הרבה תרגול"). Set the matching setting, then keep watching what actually works. Research does not support
fixing teaching to a self-reported learning style (Pashler et al. 2008). It does support adapting to what the
learner already knows and how they perform (Kalyuga 2007), and pictures placed next to words help nearly everyone
(Mayer). So a "visual" learner gets more diagrams, always with words beside them. If the results don't improve,
say so once, gently, in the recap and adjust. Never lecture about learning styles.

**Don't narrate every tweak.** Mention a change in a short clause only when the learner would notice it. List the
changes in the recap at the end.

## 5. First session: a short calibration

When there is no profile, send one short calibration step before the plan message. Skip anything the learner
already told you ("אני סטודנטית למשפטים, תסבירי בקצרה" already answers two of these).

- If the environment has a tool for tappable multiple-choice questions (for example `AskUserQuestion` or
  `ask_user_input`), use it with up to three questions:
  1. "איך לפנות אליך?": זכר, נקבה, רבים.
  2. "מה הכי עוזר לך ללמוד?" (several allowed): תרשימים וציורים, הסבר מילולי מפורט, הרבה תרגול ושאלות,
     דוגמה לפני ההגדרה.
  3. "על מה אפשר לבנות?" (free text): התחום שלך, ומה כבר מוכר לך (שפות תכנות, כלים, תחביבים).
- Without such a tool, send one compact message with the three questions, the only exception to one question
  per message, and add "אפשר לדלג, אלמד תוך כדי".
- Set the answers in the profile, use defaults for everything else, and start. If the learner skipped the
  question on address, infer it from their own Hebrew ("אני צריכה", "אני בטוח") and stay neutral until then.
- While waiting, extracting and reading the material is fine.

## 6. Returning learner

- Read the profile before anything else and apply every setting from the first message.
- Open with one line on what you are keeping, so the learner can correct it: "ממשיכים כמו בפעם הקודמת: מקטעים
  קצרים, הרבה תרשימים ושתי שאלות לכל מושג."
- Watch for the "דפוסי חשיבה שחוזרים" items and probe them when the material touches them.

## 7. Mid-session check-in

Once per session, right after the first teach-back, make the next message only a check-in question, with
tappable options when the tool exists: "הקצב והסגנון מתאימים?" with ככה טוב, יותר ציורים, יותר הסבר, יותר תרגול,
פחות טקסט, מהר יותר. Skip it when the learner already gave feedback on format or pace in this session.

## 8. At close: update the profile

- Update the settings that moved, add a line of evidence for each to "מה עובד" or "מה פחות עובד", add any thinking
  pattern that repeated (a habit like "עונה על 'מה' לפני ששאל 'למה'", not a single topic error, which belongs in
  `session-log.md`), append to "יומן שינויים", and update the date, the session count and the course list.
- Keep it short: merge duplicate lines and drop evidence that later sessions contradicted.
- Keep it about learning. If the learner mentions a diagnosis, health issue or other personal matter, record
  only its effect on learning in their words ("מעדיף מקטעים קצרים והפסקות"), never the matter itself: the file
  gets uploaded, synced and sometimes shared.
- In the recap, one line says what changed ("עדכנתי את הפרופיל: יותר תרשימים, שתי שאלות לכל מושג"), then send or
  write the file as in section 1.
