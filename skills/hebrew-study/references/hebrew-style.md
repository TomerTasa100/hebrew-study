# Hebrew style and RTL/LTR rules

Read before writing a turn, `content.json`, `guide.md` or `learner-profile.md`. These rules exist because the output is
read by a Hebrew speaker under exam pressure: translated-sounding Hebrew costs attention, and a line that starts
with an English token renders left-to-right and scrambles the sentence.

## Voice

- Israeli academic register with spoken rhythm. Short sentences. Verbs early. Speak to the learner directly, in
  their form of address (below), not impersonally ("שימי לב" or "שים לב", not "יש לשים לב").
- Match the profile's `tone` ("ענייני", "קליל") without adding praise paragraphs.
- Kill translationese. Rewrite any sentence built on an English skeleton:
  - "ניתן לראות כי" → "רואים ש"
  - "על מנת ל" → "כדי ל"
  - "באופן כזה ש" → "כך ש"
  - "מהווה" (as a copula) → "הוא / היא"
  - "ישנם מספר" → "יש כמה"
  - "בעל חשיבות רבה" → "חשוב"
- Follow the profile's `terms`: as-course (default) means the lecturer's term leads; english-first leads with the
  English term and glosses it in Hebrew once.
- Prefer the term the lecturer used. If the slides say "תהליכון", do not switch to "חוט" halfway through.
- Explain with one analogy, then drop it. An analogy that is stretched across three paragraphs becomes the thing
  the learner remembers instead of the concept.

## Form of address (gender)

Hebrew marks gender on verbs, adjectives and pronouns, so every turn commits to a form. Getting it wrong is
noticeable and alienating; a public skill meets men, women and people who prefer plural.

- Use the profile's `address`:

  | `address` | Examples |
  |---|---|
  | m | שים לב, נסה, תסביר, בטוח, ענית |
  | f | שימי לב, נסי, תסבירי, בטוחה, ענית |
  | plural | שימו לב, נסו, תסבירו, בטוחים, עניתם |

- Until it is known, phrase neutrally: first-person plural ("ננסה", "נבדוק", "נעבור"), questions built on a noun
  ("במילים שלך, בשתי שורות: איך X עובד?", "כמה ביטחון, 1–4?", "ניחוש:"), or an infinitive ("כדאי לשים לב").
- Infer the form from the learner's own Hebrew ("אני צריכה", "אני בטוח", "הבנו") and switch to it; record it
  in the profile. Never guess from a name. If a few turns pass with no clue, plural is an acceptable default.
- Never use slash forms ("שים/י", "תסביר/י"): they break the reading rhythm on every line.
- The examples across this skill's files use different forms. Convert each one to the learner's form.
- Commands the learner types to you (`רמז`, `דלג`, `עצור`, "תבחן אותי") are theirs; their form doesn't matter.

## Terminology

- First mention: Hebrew term, then the English in parentheses: "זמן אמת (Real-Time)". Afterwards use whichever
  reads more naturally; for acronyms (PCB, TCP, SQL) and code identifiers always use English.
- Code identifiers, function names, flags, file names and formulas stay in English, wrapped so they read as one
  unit: backticks in markdown and JSON strings, `<span dir="ltr">` in HTML.
- When a Hebrew term has several accepted translations (e.g. "מצביע" / "פוינטר"), pick the course's and add the
  other once in parentheses.
- Numbers: Hebrew words for one to ten in prose ("שלושה מצבים"), digits for data, slide numbers and anything the
  learner will compute with.

## RTL/LTR mechanics

Renderers pick a paragraph's direction from its first strong character. So:

- Every line the learner reads starts with a Hebrew word: paragraphs, bullets, numbered items, headings, every
  table cell, blockquotes, captions, diagram labels and legends, in chat and in files. Not with a code span, a
  number, an English word, an emoji or a symbol. `scripts/check_hebrew.py` checks this; run it on every file and
  visual before sending.
  - Bad: `PCB` מחזיק את מצב התהליך
  - Good: המבנה `PCB` מחזיק את מצב התהליך
  - Bad: 3 מצבים
  - Good: שלושה מצבים
  - Bad (heading): ## Mutex מול Semaphore
  - Good: ## ההבדל בין Mutex ל-Semaphore
  - Bad (table cell): | 5 שורות |
  - Good: | חמש שורות |
  - Bad: 2000 פעמים, לא תמיד
  - Good: בערך 2000 פעמים, לא תמיד
  - Bad (concept name as a heading): ## Deadlock
  - Good: ## קיפאון (Deadlock)
- Code, math and terminal commands go in fenced blocks on their own lines. Fenced blocks are always LTR and safe.
- Inline math in markdown: `$...$` with the Hebrew sentence around it starting in Hebrew. In `content.json` the
  hub renders `$...$` with KaTeX inside an isolated LTR span, so formulas can sit mid-sentence.
- Visuals (inline HTML or SVG): every word is Hebrew: the title, every box label, every arrow label, the legend
  and the caption. An English term goes in parentheses after the Hebrew ("תהליכון א (Thread A)"); code identifiers
  may sit inside a Hebrew label ("המשתנה counter"). Set `dir="rtl"` on the root element so text aligns right.
- Mermaid: node labels short and Hebrew-only. Mixed labels like `[תהליכון Thread]` render unpredictably in SVG
  text. Use `flowchart RL` for sequential flows so arrows read right-to-left; use `TD` for hierarchies. Put a
  one-line Hebrew legend under the diagram.
- No ASCII-art diagrams with words: a code block is left to right, so Hebrew words in it scramble and English
  words break the rule. Use a visual, Mermaid or a Hebrew chain ("תהליך ← תהליכונים ← זיכרון משותף").
- Tables: every cell starts with a Hebrew word, the header row included. Keep English terms inside cells, after
  a Hebrew word, in backticks when they are code. A cell may hold only a number or a date.
- Lists of mixed items: lead each bullet with the Hebrew noun that names the thing (הפונקציה, המשתנה, השדה,
  הפרוטוקול, הסעיף).

## Turns in chat

- One question per turn, ending with a question mark. No preamble longer than one sentence.
- Start the turn with a Hebrew word even when quoting code: "הקוד הזה: `x = x + 1` — מה הערך של…".
- Feedback formula: what was right (one clause) → what was off (one clause) → the next question. Never a
  paragraph of praise, whatever the profile's `tone`.
- Hints are questions, not statements: "מה קורה למחסנית כשקוראים לפונקציה?" rather than the statement "המחסנית גדלה בכל קריאה".
