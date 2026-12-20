# Changelog

All notable changes to this project are listed here.

## [1.3.0] - 2026-12-20

### Added
- `check_hebrew.py`: checks that every line starts with a Hebrew word, including headings, list items, table cells, captions, Mermaid labels, and the text and labels of HTML and SVG visuals. It reads Markdown, HTML, SVG and JSON files, or a reply from standard input.
- `build_hub.py` refuses to build the quiz page if any question, option, card or label starts with English, a number or code.

### Changed
- The skill states the rule for every line the tutor writes, with examples for concept names, numbers and code, and runs the checker on the study guide, session log, learner profile and visuals.
- Visuals are written in Hebrew only, with a Hebrew fallback when a diagram would need English labels.
- The study guide template starts every heading in Hebrew.
- README: a Hebrew banner title, Hebrew-first table cells and citations, and an explanation of the rule.

## [1.2.0] - 2026-12-20

### Added
- Course folders: every file gets a role from its file or folder name (lecture, practice, exam, summary, solution), `filter.py --list` prints the course map, and `--roles` selects teaching material and past exams separately.
- Past exams: the tutor weighs concepts by what the exams test, asks the real exam question at the end of a concept, checks answers against solution files without showing them first, and runs an exam simulation on request.

### Fixed
- PDFs that store Hebrew words left to right (such as browser-made PDFs) now extract in the right word order, with brackets, punctuation and English phrases in place. PDFs that store logical order are unchanged.

### Changed
- README: annotated real screenshots from Claude (including a visual explanation), a simpler banner, and a course folder guide.

## [1.1.0] - 2026-12-20

### Added
- Learner profile (`learner-profile.md`): a short first-session calibration, twelve adaptive settings, a mid-session check-in, and an update after every session with the reason for each change.
- Hebrew form of address (masculine, feminine, plural), inferred from the learner's own Hebrew, with neutral phrasing until it is known.
- Claude Code plugin and marketplace manifests, and an icon.

### Changed
- Hint ladder, session length and closing steps are now the same across all reference files.
- The skill describes any learner, not one specific person, and anchors new ideas to each learner's own background.
- Flashcards and quiz page buttons use gender-neutral Hebrew.
- The content schema example is marked as a shape example, with the builder's minimums spelled out.

## [1.0.0] - 2026-12

### Added
- Dialogue tutor in Hebrew: chunk, one question, feedback, teach-back, recap.
- Slide extraction and topic filtering, flashcards and quiz page, spaced review plan.
