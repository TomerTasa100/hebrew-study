<p align="center">
  <img src="docs/images/banner-v2.webp" alt="hebrew-study: a private tutor in Hebrew, from your own slides" width="100%">
</p>

<p align="center">
  <a href="https://github.com/TomerTasa100/hebrew-study/releases/latest"><img src="https://img.shields.io/github/v/release/TomerTasa100/hebrew-study?style=flat-square&color=333A9E&label=release" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/TomerTasa100/hebrew-study?style=flat-square&color=128C99" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Claude-skill%20%2B%20plugin-D97757?style=flat-square" alt="Claude skill and plugin">
  <img src="https://img.shields.io/badge/lang-Hebrew-F5A623?style=flat-square" alt="Hebrew">
</p>

<p align="center">
  <a href="README.md">עברית</a> · <b>English</b>
</p>

Upload your course material, write "teach me X", and get a study conversation in Hebrew: a short explanation, one question, feedback, repeat. Every explanation comes with its slide number, and the tutor adapts to you every session.

## Contents

- [What it looks like](#what-it-looks-like)
- [Highlights](#highlights)
- [Course folder](#course-folder)
- [It adapts to you](#it-adapts-to-you)
- [Installation](#installation)
- [Usage](#usage)
- [Why it works](#why-it-works)
- [Privacy](#privacy)

## What it looks like

Screenshots from a real conversation in Claude, on a sample lecture. The amber boxes mark what the skill did, and the arrows explain why (labels in Hebrew).

**Opening a session:** the skill runs, a short plan, personalization, and the big picture first.

<p align="center">
  <img src="docs/images/demo-start.png" alt="Session opening, annotated" width="100%">
</p>

**Every step:** feedback without giving the answer away, an anchor to something you know, a source, and one question.

<p align="center">
  <img src="docs/images/demo-chunk.png" alt="A session step, annotated" width="100%">
</p>

**A visual explanation:** a diagram of the mechanism, and the profile updating after you ask for drawings.

<p align="center">
  <img src="docs/images/demo-visual.png" alt="A visual explanation, annotated" width="100%">
</p>

## Highlights

| Feature | In practice |
|---|---|
| **Teaches only from your material** | Every explanation carries its slide number, so you can check it against the deck. |
| **Asks instead of lecturing** | Every message ends with exactly one question, and a hint always comes before the answer. |
| **Learns you** | A personal profile updated after every session: how much text, how many diagrams, how many questions, what pace. |
| **Knows your exams** | With past exams in the folder, it focuses on what gets tested and asks in the exam's style. |
| **Natural Hebrew** | Israeli phrasing in your form of address, with lines that don't scramble when Hebrew and English mix. |

### How a session runs

1. **Short intro:** first time only, three skippable questions.
2. **Big picture and a guess:** a map of the topic, and a guess question before any explanation.
3. **Explain and ask:** for each concept, a short explanation with its source and one question.
4. **In your own words:** every three concepts, a short teach-back to find the real gap.
5. **Recap:** what is solid, what to ask again, and a profile update for next time.

## Course folder

One folder per course works best. The tutor tells what each file is from its file or folder name:

```
operating-systems/
├── lectures/     lecture-01.pdf, lecture-02.pptx ...
├── tirgul/       tirgul-01.pdf ...
├── exams/        exam-2024-moed-a.pdf, exam-2024-moed-a-solution.pdf
└── summaries/    (optional)
```

| Kind | Names it recognizes | What it does with them |
|---|---|---|
| Lectures | lecture, slides, הרצאה, מצגת | Teaches from them, with slide numbers |
| Practice | exercise, homework, tirgul, תרגול | Teaches and drills from them |
| Exams | exam, quiz, moed, midterm, מבחן, מועד | Focuses on what gets tested, and ends each concept with the real exam question |
| Solutions | solution, פתרון | Checks your answer with them, never shows them before you try |

Attach the folder's files to a chat, connect the folder in the Claude desktop app, or work from inside it in Claude Code.

## It adapts to you

An explicit request ("less text", "more diagrams") changes a setting at once. A pattern the tutor notices, such as better answers after a diagram, moves a setting only after two consistent signals.

Example over three sessions:

| Setting | Session 1 | Session 3 | Why |
|---|---|---|---|
| Explanation length | 5 lines | 4 lines | The learner asked for less text |
| Diagrams | When needed | Almost always | More correct answers after diagrams |
| Questions per concept | 1 | 2 | Recalls well, struggles to apply |

Everything is saved in `learner-profile.md`, a Hebrew file that belongs to you and that you can read and edit. It tracks form of address, background, explanation length, diagrams, example-first or rule-first, questions per concept, starting difficulty, hint pace, analogies, terminology, session length and tone.

## Installation

### Claude (web and desktop app)

1. Download `hebrew-study.zip` from [Releases](https://github.com/TomerTasa100/hebrew-study/releases/latest).
2. In Claude, open the Plugins page, click Add and choose Upload plugin.
3. Select the downloaded file.

Code execution and file creation must be turned on in Claude's settings.

### Claude Code

```bash
claude plugin marketplace add TomerTasa100/hebrew-study
claude plugin install hebrew-study@tomertasa
```

## Usage

| Goal | What to write |
|---|---|
| Learn a topic | "תלמד אותי תהליכונים וסנכרון ממצגות 3-4" or "teach me threads from slides 3-4" |
| Practice | "תבחן אותי על פרק 2" or "quiz me on chapter 2" |
| Exam simulation | "תבחן אותי כמו במבחן על תהליכונים" or "quiz me like the exam on threads" |
| Continue | Upload the files from the last session and write "continue the session on threads" |
| Change style | "less text", "more diagrams", "slower" |

During a session, type `רמז` (hint), `דלג` (skip), `תשובה` (answer) or `עצור` (stop) at any time.

Each session ends with a three-line recap and two files: `session-log.md` (where you stopped) and `learner-profile.md` (your profile). You can also ask for a flashcards and quiz page or a review plan built around your exam date.

> **Tip:** put `learner-profile.md` in a Claude Project so every chat there starts from it.

## Why it works

| Principle | What the tutor does | Source |
|---|---|---|
| Retrieval practice | Every message ends with a question | Dunlosky et al., 2013 |
| Guess before explaining | A guess question before each topic | Pan & Sana, 2021 |
| Hints before answers | The answer comes only after hints | Bastani et al., 2025 |
| Self-explanation | "In your own words" every three concepts | Bisra et al., 2018 |
| Spaced review | A review plan built around the exam date | Cepeda et al., 2008 |
| Adapt to results | The profile moves on evidence, not on "learning styles" | Pashler et al., 2008 |

Details: [`pedagogy.md`](skills/hebrew-study/references/pedagogy.md).

## Privacy

The skill sends nothing anywhere. The profile and logs are files that stay with you, and the profile keeps only what relates to learning.

## Contributing and license

Found a bug or have an idea? Open an [issue](https://github.com/TomerTasa100/hebrew-study/issues). See the [CHANGELOG](CHANGELOG.md) for what changed in each version.

Every line the tutor writes starts with a Hebrew word, so right-to-left text never flips. `check_hebrew.py` enforces it, and `build_hub.py` refuses to build a page that breaks it. Run it on any Hebrew file you change:

```bash
python3 skills/hebrew-study/scripts/check_hebrew.py README.md
```

[MIT](LICENSE) © Tomer Tasa
