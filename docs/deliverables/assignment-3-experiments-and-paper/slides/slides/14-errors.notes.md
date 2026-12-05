Say (about 30 s):

Where does the model still go wrong? Direction is almost solved: only about one in a hundred directional examples gets its direction flipped. Most errors are about whether any relation holds at all. A third of the gold negatives are given a relation anyway.

[pause]

And some gold labels are arguable. "Nigeria lawmaker" and "Nigerian MP" are labelled Negative, and every seed answered Equivalence.

---

Preparation (read before the talk, not aloud)

What this slide is for: show where the remaining errors are, and that direction itself is nearly solved.

Background:
- Error types, for the proposed system averaged, mean of three seeds, each as a rate over the examples where that error is possible:
  - Negative given a relation (the paper calls it spurious relation): 0.333 of the 106 gold negatives. A third of the true negatives get a relation.
  - Relation missed: 0.087 of the 554 related examples are answered Negative.
  - Wrong granularity: 0.036 of the 554 related examples, confusing Equivalence with a one-way relation.
  - Direction flipped: 0.011 of the 380 directional examples get Forward and Backward swapped.
- So the task's named difficulty, direction, is close to solved; the hard part is whether any relation holds.
- The example: "Nigeria lawmaker" and "Nigerian MP" are labelled Negative in the data; every seed answered Equivalence. Many people would agree with the model, which shows that some gold labels are debatable.
- Two of us rated 40 seeded errors for whether the gold label is right, without seeing each other's ratings. Both called most items arguable (29 and 22 of 40); agreement kappa 0.53. Because the raters are authors, we treat this as a sign, not a measurement of label noise.
- Caveat: the category word lists were written after the predictions existed, so the categories describe errors after the fact.

If asked:
Q: Are the labels wrong? A: Some are arguable, but we cannot estimate how many; independent annotators would be needed.
Q: What else causes errors? A: Prepositions: the model errs on 0.183 of the 229 examples whose phrases differ in a preposition. The pilot study found the same.
