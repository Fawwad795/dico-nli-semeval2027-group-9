# Slides

`same-words-flipped-order.pdf` and `.pptx`: 16 slides for an 8-minute slot, built from `slides/*.html` on the DiCo-NLI Slides design system (`design-system/`). Each slide's speaker notes, in `slides/<slide>.notes.md` and on the PPTX notes pages, are the full script of what to say, with its spoken time and `[pause]` marks. Together the scripts come to about 7 minutes at 130 words a minute, which leaves room for pauses within the slot. Below each script, a preparation section, read before the talk and not aloud, explains the background, what every number on the slide means, and the likely questions with their answers. Every PPTX slide is a single image, so text is changed in the HTML and the deck is rebuilt; it cannot be edited in PowerPoint.

## Order

1. Title. 2 to 4: the task, the four labels and the length cue in the data. 5 and 6: why consistency alone misleads, and the research question. 7 and 8: the method and the experimental design. 9 to 13: results against the encoder, symmetrized decoding, the consistency loss, two ablations and the error categories. 14: limitations and next steps. 15: conclusion. 16: demo.

## Validation (5 December 2026)

- No critical, major or minor finding from the automated checks, apart from the cover title wrapping to two lines, which the design system allows on the cover.
- Every number on a slide occurs in a file listed under `sources` in `deck.json`: the results tables, the error-analysis rates and the committed probabilities of the demo case.
- PowerPoint render-back: the PPTX opened in PowerPoint 16 and every exported slide matched the rendered image.
- Visual review of every slide and the contact sheet, by the same session that edited the deck. Overall score 81.2 / 100, "ready with warnings".

## Demo

Slide 16 shows the seeded demo case *A red and white double decker bus is parked* / *Parked white double decker bus*, from the committed probabilities of seed 13. In the talk, run replay mode on it (`scripts/demo/README.md`); a live run takes about a minute to load the model, and the recorded live output of the four seeded cases is in `../demo/`.
