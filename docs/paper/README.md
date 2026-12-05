# Paper

LaTeX source of the Assignment 3 paper, in the ACL template (preprint mode). The built PDF is `docs/deliverables/assignment-3-experiments-and-paper/SemEval_Task2_DiCo_NLI_Group_9_Assignment_3.pdf`.

## Build

From this folder, with a LaTeX distribution installed:

```
latexmk -pdf main
```

or `pdflatex main && bibtex main && pdflatex main && pdflatex main`. The source also compiles on Overleaf: upload this folder and set `main.tex` as the main document.

## Layout

- `main.tex`: preamble, title block and the order of the sections.
- `sections/`: one file per section, `01-abstract.tex` to `11-conclusion.tex`, and `A-appendix.tex` with every appendix.
- `figures/`: the figures as PDF, copied from the `experiments/` folders that generated them.
- `references.bib`: the bibliography.

Every number in the paper comes from a file under `experiments/`; a comment beside it in the source names the file.
