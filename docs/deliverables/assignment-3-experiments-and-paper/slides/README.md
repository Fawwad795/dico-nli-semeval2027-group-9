# Slides

`same-words-flipped-order.pdf` and `.pptx`, 18 slides, built from `slides/*.html` with the `presentation-creator-validator` skill on the DiCo-NLI Slides design system (`design-system/`, imported unchanged). Every PPTX slide is one image: edit the HTML and rebuild. Speaker notes add up to about 9 minutes with the demo (8 without). The slot (7 to 8 minutes) and the date (21 December 2026) are assumptions; **the professor has not confirmed either**, and no timed run was made. Skip slides 8 and 11 to fit.

Build: `uv run --group slides python .claude/skills/presentation-creator-validator/scripts/deck.py build docs/deliverables/assignment-3-experiments-and-paper/slides`

## Validation, and why each remaining major issue stays

No critical issue. The independent visual review (a fresh agent) covers this build. PowerPoint render-back was verified on 4 December 2026 on Windows with PowerPoint 16: the skill's `inspect-pptx` opened the committed PPTX in PowerPoint and exported all 18 slides, with no critical, major or minor finding, and the exported slides were looked at on a contact sheet.

- **Slide 1, title wraps to two lines.** The design system allows two lines on the title slide.
- **Slides 10, 12, 13, glyph fallback.** The design system's `VerdictTag` draws ○ and ▲, which Nunito does not contain. Component files were not overridden. To report to Fawwad.
- **Slide 8, dense architecture figure.** Issue #29 asks to reuse it. Skip it when short of time.

Not in the deck: Ahmad's error categories and seeded demo cases. The example pair is a separate seed-13 draw (see `brief.md`).
