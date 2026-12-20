<p align="center">
  <img src="docs/images/banner.webp" alt="hebrew-study: a Hebrew-speaking tutor that learns you" width="100%">
</p>

<p align="center">
  <a href="https://github.com/TomerTasa100/hebrew-study/releases/latest"><img src="https://img.shields.io/github/v/release/TomerTasa100/hebrew-study?style=flat-square&color=333A9E&label=release" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/TomerTasa100/hebrew-study?style=flat-square&color=128C99" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Claude-skill%20%2B%20plugin-D97757?style=flat-square" alt="Claude skill and plugin">
  <img src="https://img.shields.io/badge/lang-Hebrew-F5A623?style=flat-square" alt="Hebrew">
  <img src="https://img.shields.io/badge/python-3-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3">
</p>

<p align="center">
  <a href="README.md">עברית</a> · <b>English</b>
</p>

> **A private tutor that teaches from your own slides, as a conversation in Hebrew, and gets better at teaching you every session.**

Upload your course slides, write "teach me X", and get a study dialogue: a short chunk, one question, feedback, repeat. No long summaries, nothing that isn't in your material, and a slide number on every explanation.

## Contents

- [Highlights](#highlights)
- [What a session looks like](#what-a-session-looks-like)
- [It adapts to you](#it-adapts-to-you)
- [Why it works](#why-it-works)
- [Installation](#installation)
- [Usage](#usage)
- [Privacy](#privacy)
- [Repository layout](#repository-layout)

## Highlights

| Feature | What it means in practice |
|---|---|
| **Teaches only from your material** | Every chunk ends with its slide number, so every explanation can be checked against the deck. |
| **Asks instead of lecturing** | Every message ends with exactly one question, and a hint always comes before the answer. |
| **Learns you** | A personal profile, updated after every session: how much text, how many diagrams, how many questions, what pace. |
| **Natural Hebrew** | Israeli phrasing without translationese, in your form of address (masculine, feminine or plural), with lines that don't scramble when Hebrew and English mix. |
| **Research-based** | Retrieval practice, guessing before explanation, spaced review, with sources. |
| **Exam-ready outputs** | A flashcards and quiz page that opens in the browser, and a review plan built around your exam date. |

## What a session looks like

<p align="center">
  <img src="docs/images/demo.png" alt="Example session in Hebrew: a request, a topic map, a guess question, and an explanation chunk with its source and a question" width="760">
</p>

Every tutor message has the same shape: one line of feedback on the last answer, a short chunk tied to something you already know, a diagram when there are moving parts, the source slide, and one question. Then it waits for you.

<p align="center">
  <img src="docs/images/flow.png" alt="The five steps of a session" width="100%">
</p>

The five steps: a short intro (first time only), the big picture and a guess question, chunk-and-question for every concept, a teach-back in your own words every three concepts, and a recap that updates your profile for next time.

## It adapts to you

The first time, the tutor asks three quick, skippable questions: how to address you, what helps you learn, and what you already know.

From then on it learns as it goes. An explicit request ("less text", "more diagrams") changes a setting at once. A pattern it notices on its own, such as more correct answers after diagrams, moves a setting only after two consistent signals, one step at a time.

<p align="center">
  <img src="docs/images/profile.png" alt="Example of a learner profile changing over three sessions, with the reason for each change" width="100%">
</p>

After every session it updates `learner-profile.md`: a Hebrew file that belongs to you and that you can read and edit. It tracks your form of address, background, chunk length, diagram density, example-first or rule-first, questions per concept, starting difficulty, hint pace, analogies, terminology, session length and tone.

Stated preferences such as "I'm a visual learner" are honoured, but settings move on results. There is no good evidence for matching teaching to self-reported learning styles; there is evidence for adapting to prior knowledge and performance.

## Why it works

| Principle | What the tutor does | Source |
|---|---|---|
| Retrieval practice | Every message ends with a question | Dunlosky et al., 2013 |
| Guess before explaining | A guess question before each new topic | Pan & Sana, 2021 |
| Hints before answers | A hint ladder; the answer comes last | Bastani et al., 2025 (PNAS) |
| Pictures next to words | A diagram beside the explanation when there's a process | Mayer, Multimedia Learning |
| Self-explanation | "In your own words" every three concepts | Bisra et al., 2018 |
| Spaced review | A review plan built around the exam date | Cepeda et al., 2008 |
| Adapt to results | A profile that moves on evidence, not labels | Pashler et al., 2008; Kalyuga, 2007 |

Details: [`pedagogy.md`](skills/hebrew-study/references/pedagogy.md).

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

### Manual

```bash
git clone https://github.com/TomerTasa100/hebrew-study.git
cp -r hebrew-study/skills/hebrew-study ~/.claude/skills/
```

## Usage

Attach your course material (PDF, PowerPoint, Word, Markdown or text) and write, in Hebrew or English:

| Goal | What to write |
|---|---|
| Learn a new topic | "תלמד אותי תהליכונים וסנכרון ממצגות 3-4" or "teach me threads from slides 3-4" |
| Practice only | "תבחן אותי על פרק 2" or "quiz me on chapter 2" |
| Continue where you stopped | Upload both files from the last session and write "continue the session on threads" |
| Change style mid-session | "less text", "more diagrams", "slower", "more questions" |
| Prepare for an exam | "my exam is on January 20, make me a review plan" |

During a session you can type `רמז` (hint), `דלג` (skip), `תשובה` (answer) or `עצור` (stop) at any time.

Each session ends with a three-line recap, `session-log.md` (where you stopped on the topic), `learner-profile.md` (you, updated) and one output of your choice: a cheat sheet you write yourself and get corrected, a flashcards and quiz page, or a review plan.

> **Tip:** put `learner-profile.md` in a Claude Project's files so every chat in that project starts from it, and replace it after each session.

## Privacy

- **No server:** the skill sends nothing anywhere. The profile and logs are files that stay with you.
- **Learning only:** if something personal comes up, the profile keeps only its effect on learning, never the detail itself.
- **Quiz page:** loads fonts, math and diagram libraries from the internet; progress is stored only in your browser.

## Repository layout

```
hebrew-study/
├── .claude-plugin/          # plugin manifest, marketplace entry, icon
├── skills/hebrew-study/
│   ├── SKILL.md             # the tutor's instructions
│   ├── references/          # pedagogy, Hebrew style, hint ladder, learner profile
│   ├── scripts/             # extract slides, filter by topic, build quiz page, review plan
│   └── assets/              # flashcards and quiz page template
└── docs/images/             # images for this README
```

## Contributing

Found a bug or have an idea? Open an [issue](https://github.com/TomerTasa100/hebrew-study/issues). See the [CHANGELOG](CHANGELOG.md) for what changed in each version.

## License

[MIT](LICENSE) © Tomer Tasa
