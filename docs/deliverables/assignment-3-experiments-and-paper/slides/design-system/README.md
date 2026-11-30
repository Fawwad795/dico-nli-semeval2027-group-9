The visual and writing rules for Group 9's Assignment 3 talk on SemEval-2027 Task 2 (DiCo-NLI), made for people who have never heard of natural language inference. The deck tells one story with pictures and few words: soft shapes, warm colours, one idea per slide. Build every slide from these tokens and components; the values carry over as listed in `tokens.json`.

## Content fundamentals

The audience is classmates, guests and a professor who may not know NLP. They should follow the story from the pictures alone, and understand each slide within five seconds.

### Less words, more impact

- **One idea per slide.** If a slide needs "and", it is two slides.
- **The title is the point**, in plain words, sentence case, eight words at most, no full stop: "Flip the pair, flip the answer", not "Task formulation".
- **About twenty words per slide**, title included, source note and component labels not counted. A lead sentence under the title is optional and has twelve words at most.
- **Show, then say.** Reach for a component before a sentence: a `PhrasePair` for an example, a `BigNumber` for the one number that matters, `CompareBars` for "who is better", a `StoryPath` for "how it works", a `Callout` for the takeaway. Bullets are a last resort: two at most, five words each.
- **Plain words first, the technical term once.** Introduce a term with a picture and its everyday meaning, then use it: "how often it is right (weighted F1)". After that slide, the term alone is fine.
- **Speak to people:** "we", "the model", "a pair". No exclamation marks, no emoji, no hype ("revolutionary", "significantly" unless a test says so, "state of the art").

### Numbers stay honest

- **Numbers are exactly as measured.** Three decimals for scores (0.807). A friendly gloss may sit beside the exact number, never replace it, and starts with "about": "about 4 in 5 right".
- **Every number names its file.** A `SourceNote` in the footer of each slide that shows one.
- **Trained systems are mean ± standard deviation** over seeds 13, 42 and 1234. A one-seed number says so on the slide: "one seed" in the label or a `single-run` VerdictTag.
- **Use the paper's words for verdicts** in `VerdictTag`s ("shown", "not shown", "mixed", "non-inferior", "equivalent"); in plain speech, "not shown" means "we cannot tell them apart", never "no effect".
- **Results that go against us** get the same space and size as results that support us.
- **Never show SoftCons alone:** answering Equivalence every time scores 1.000 on it.

### Naming

- The four labels everywhere as Equivalence, Forward entailment, Backward entailment, Negative / other; codes EQ, FWD, BWD, NEG only inside a `LabelChip`. For lay listeners, say what they mean once: "same meaning", "the first says more", "the second says more", "something else".
- Phrases are quoted exactly as released, inside a `PhrasePair`.

## Visual foundations

### Shape: soft, never pointy

- **No square corners anywhere.** Cards use `radius-lg` (32px), bubbles and callouts `radius-xl` (48px), phrase bubbles and table rows `radius-md` (20px), images inside cards `radius-sm` (12px). Chips, tags, kicker pills, bar tracks and bar fills are pills (`radius-pill`). Discs are circles.
- **Lines are round:** every stroke has round caps and joins; story paths are dotted lines of round dots.
- **Depth is gentle:** one shadow, `shadow-soft`, under cards and bubbles that sit on the slide. Never stacked, never coloured, never on text.

### Colour

- **Ground:** `surface`, a warm cream, on every slide. Cards and bubbles sit on it in `surface-raised`. Present in the light theme; projectors wash dark slides out.
- **Text:** `ink` for titles, numbers and body; `ink-secondary` for leads and labels; `ink-muted` for source notes and slide numbers. `ink-faint` is never text.
- **The four label colours are data, not decoration.** `equivalence`, `forward`, `backward` and `negative` equal the paper's figure palette (`src/dico_nli/plotting.py`), so a chip, a bar or a disc matches the figure beside it. Use them only where a label is meant. Their `-soft` tints make soft grounds for chips and pictogram discs; their `-text` values colour codes and pictogram strokes.
- **One emphasis colour:** `highlight`, a butter yellow. It marks the proposed system (its row, its bar label), the `Callout`, the current step of a `StoryPath` and the section number. Nothing else is highlighted.
- **States are shapes, not hues:** a `VerdictTag` is a filled pill when shown, dashed when mixed, a faint outline when not shown. No green for better, no red for worse.

### Type

- **Display:** Fraunces with its SOFT axis at 100: a friendly serif with rounded terminals. `title-slide` 104px, `section-title` 88px, `slide-title` 64px, `hero-number` 104px, `metric` 88px.
- **Text:** Nunito, a rounded sans: `lead` 40px, `body` 34px, `label` 28px bold, `table` 28px, `caption` 24px.
- Numbers always in tabular lining figures. Sentence case everywhere; no all-caps labels.
- **Nothing below 24px** on the 1920 by 1080 canvas. A title that needs two lines is too long (the title slide may take two).

### Layout

- Canvas 1920 by 1080 (16:9). Margin `space-6` (96px) on all four sides.
- A content slide stacks kicker pill, title, the visual, and footer, with `space-4` (40px) between blocks. The visual takes most of the slide; empty cream around it is intended.
- Two parts sit `space-5` (64px) apart. Left-align text; centre a single hero visual.
- The footer holds the `SourceNote` on the left and the slide number in a soft pill on the right.

### Figures and charts

- **Complex charts come from the paper** through `FigurePanel` (a rounded white card): export the committed PDF at twice its display size. Never redraw a complex chart.
- **Simple comparisons may be drawn** with `CompareBars` or `BigNumber` when the point is one score across a few systems: same numbers, same files, bars always from zero.

### Motion

- No slide transitions and no animated builds. The live demo is the only moving part of the talk.

## Components

| Component | Tells the story by | Typical slide |
|---|---|---|
| `Slide` | title, section (big number pill and pictogram) and content variants | every slide |
| `Pictogram` | a hand-drawn line icon on a soft disc | section dividers, steps, callouts |
| `PhrasePair` | two speech bubbles, the relation between them, and the flipped pair | the task |
| `StoryPath` | three to five illustrated steps on a dotted path | how the method works |
| `BigNumber` | one number inside a ring, with a plain gloss | the headline result, the bar to beat |
| `CompareBars` | soft zero-based bars for a few systems on one score | who is better |
| `Callout` | the takeaway as a speech bubble | the end of a section, the conclusion |
| `MetricReadout` | the three official scores as soft cards | when all three scores matter |
| `ResultTable` | exact numbers in a soft card, rows separated by space | the one exact-comparison slide |
| `VerdictTag` | the pre-registered verdict as a pill | beside a claimed difference |
| `LabelChip` | a label's dot, code and name in a pill | wherever a label is named |
| `FigurePanel` | a paper figure in a rounded white card | data observations, the architecture |
| `SourceNote` | the file behind the numbers | the footer of every numeric slide |
| `DemoReadout` | the model's answers in both orders | the live demo |

## Slide plan

The brief (section 7.1) fixes the order. Each part opens with a section slide (`part` number and a pictogram), then two to four slides with one visual each:

1. **The puzzle:** title slide; a `PhrasePair` with `showReverse` ("Flip the pair, flip the answer"); the four labels as `LabelChip`s with their everyday meanings; one `Callout` on why consistency matters.
2. **What the data shows:** one observation per slide, each as a paper figure or a `BigNumber`; the question we ask as a `Callout`.
3. **Our idea:** a `StoryPath` of the method (read the pair, answer, ask again flipped, agree); the architecture figure for those who want detail.
4. **How we test it:** a `StoryPath` or `CompareBars` of the systems we compare; the seeds said once.
5. **What happened:** a `BigNumber` for the headline; `CompareBars` with `VerdictTag`s for each comparison; one `ResultTable` with the exact numbers; two seeded examples as `PhrasePair`s.
6. **What it means:** one finding per slide as a `Callout`; limits as a short honest slide.
7. **Conclusion:** one slide, one `Callout`, no new numbers.
8. **Demo:** the `DemoReadout`, saying on screen that it runs a saved checkpoint.

## Iconography

A small built-in set of hand-drawn line pictograms (`Pictogram`, list in `DicoSlides.PICTOGRAMS`): pair, flip, swap, check, cross, question, scale, model, data, target, spark, chart, ruler, book, people. 48-unit grid, 3-unit round strokes, drawn in the disc's `-text` or ink colour on a soft disc. Use one per idea, at 112px or more; never as bullets or decoration without meaning. No emoji, no clip art, no stock illustrations, no AI-generated images. The course or university logo is not part of this system.

## Accessibility

- Every text token meets 4.5:1 on the grounds its usage note names, in both themes.
- `equivalence` is 2.6:1 on `surface`: it is never text and never the only carrier of meaning; the code EQ sits beside it in every `LabelChip`.
- No meaning relies on hue alone: labels carry codes, verdicts carry words and shapes, pictograms carry a title or a caption.
- Keyboard focus in the demo is a 3px `ink` outline with soft corners.
