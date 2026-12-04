// DiCo-NLI Slides components, exposed as window.DicoSlides. Documentation only; not type-checked.

export type Label = "EQUIVALENCE" | "FORWARD_ENTAILMENT" | "BACKWARD_ENTAILMENT" | "NEGATIVE_OTHER";
export type Tone = "neutral" | "ink" | "highlight" | "equivalence" | "forward" | "backward" | "negative" | "bare";
export type PictogramName = "pair" | "flip" | "swap" | "check" | "cross" | "question" | "scale" | "model" | "data"
  | "target" | "spark" | "chart" | "ruler" | "book" | "people";

export interface SourceNoteProps {
  /** Repository path of the file the numbers come from, e.g. experiments/.../tables/dev_scores.csv */
  path?: string;
  /** Seeds behind the numbers, e.g. "13, 42, 1234" or "13 (pipeline check)" */
  seeds?: string;
  /** Organizers' data commit, normally "588968e" */
  dataCommit?: string;
  note?: string;
  className?: string;
}

export interface SlideProps {
  /** "content" (default), "title" or "section" */
  variant?: "content" | "title" | "section";
  /** A short context tag shown in a pill above the title, sentence case */
  kicker?: string;
  /** The slide's point: one line, eight words at most (the title slide may take two lines) */
  title: string;
  /** One optional sentence under the title, twelve words at most */
  lead?: string;
  /** Title slide only: presenters */
  people?: string;
  /** Section slide only: the part number shown in a highlight pill */
  part?: number | string;
  /** Section slide only: a pictogram shown large on the right */
  icon?: PictogramName;
  /** Section slide only: the pictogram disc's tone (default "highlight") */
  tone?: Tone;
  /** Footer, left: usually a SourceNote */
  source?: any;
  /** Footer, right: text before the slide number, shown in a soft pill */
  footer?: string;
  number?: number | string;
  children?: any;
  className?: string;
}

export interface PictogramProps {
  name: PictogramName;
  /** Disc diameter in px (default 112) */
  size?: number;
  /** Disc and stroke colours (default "neutral": sunken disc, ink-secondary stroke) */
  tone?: Tone;
  /** Accessible name; omit when a caption beside it says the same */
  title?: string;
  className?: string;
}

export interface BigNumberProps {
  /** The number, from its source file; shown with `digits` decimals */
  value: number;
  /** Decimals shown (default 3) */
  digits?: number;
  /** What the number is, four words at most, e.g. "Weighted F1" */
  label?: string;
  /** A plain-language reading that starts with "about", e.g. "about 4 in 5 right" */
  gloss?: string;
  /** Draws the value as a ring when it lies between 0 and 1 (default true) */
  ring?: boolean;
  /** Ring colour: a label key for a label's score, otherwise ink */
  tone?: "equivalence" | "forward" | "backward" | "negative";
  /** Ring diameter in px (default 440) */
  size?: number;
  className?: string;
}

export interface CompareBarsItem {
  /** System name, four words at most */
  label: string;
  value: number;
  /** The proposed system only */
  highlight?: boolean;
  /** A label key when the bar is a label's score */
  tone?: "equivalence" | "forward" | "backward" | "negative";
}
export interface CompareBarsProps {
  items: CompareBarsItem[];
  /** Axis maximum; bars always start at 0 (default 1) */
  max?: number;
  digits?: number;
  ariaLabel?: string;
  className?: string;
}

export interface StoryStep {
  icon: PictogramName;
  /** Four words at most */
  title: string;
  /** Optional, eight words at most */
  note?: string;
  tone?: Tone;
}
export interface StoryPathProps {
  /** Three to five steps */
  steps: StoryStep[];
  /** Index of the step the slide is about; it gets a highlight ring */
  current?: number;
  /** Number badges on the steps (default true) */
  numbered?: boolean;
  /** Pictogram disc size in px (default 200) */
  size?: number;
  className?: string;
}

export interface CalloutProps {
  /** The takeaway, twelve words at most */
  children: any;
  /** "highlight" (default), "raised", or a label key for a label-specific point */
  tone?: "highlight" | "raised" | "equivalence" | "forward" | "backward" | "negative";
  icon?: PictogramName;
  className?: string;
}

export interface LabelChipProps {
  label: Label;
  /** "full" (default) shows code and name; "code" shows the code only */
  variant?: "full" | "code";
  className?: string;
}

export interface PhrasePairProps {
  text1: string;
  text2: string;
  /** Gold or predicted label of (text1, text2) */
  label: Label;
  /** Adds the flipped pair with Rev(label) underneath */
  showReverse?: boolean;
  note?: string;
  className?: string;
}

export interface Metric {
  /** "Weighted F1", "SoftCons" or "HardCons" */
  name: string;
  value: number;
  /** Sample standard deviation over seeds; omit for a single run */
  sd?: number;
  /** e.g. "mean of 3 seeds" */
  note?: string;
}
export interface MetricReadoutProps {
  metrics: Metric[];
  className?: string;
}

export interface Cell { mean: number; sd?: number }
export interface ResultRow {
  system: string;
  /** "single" or "symmetrized" */
  decoding?: string;
  values: Array<number | Cell | null>;
  /** The proposed system's row only */
  highlight?: boolean;
}
export interface ResultTableProps {
  columns: string[];
  rows: ResultRow[];
  caption?: string;
  className?: string;
}

export interface VerdictTagProps {
  verdict: "shown-higher" | "shown-lower" | "mixed" | "not-shown" | "non-inferior" | "equivalent" | "single-run";
  /** Replaces the default wording */
  children?: any;
  className?: string;
}

export interface FigurePanelProps {
  title?: string;
  /** Raster export of a committed figure PDF */
  src?: string;
  alt?: string;
  source?: SourceNoteProps;
  children?: any;
  className?: string;
}

export interface DemoReadoutProps {
  text1: string;
  text2: string;
  /** p(. | text1, text2) in label order EQ, FWD, BWD, NEG */
  forward: [number, number, number, number];
  /** p(. | text2, text1) as the model gives it, in the same label order */
  reverse: [number, number, number, number];
  gold?: Label;
  /** false for a NEGATIVE_OTHER instance with no reversed twin; the official consistency scores skip it. Default true */
  reversible?: boolean;
  footnote?: string;
  className?: string;
}
