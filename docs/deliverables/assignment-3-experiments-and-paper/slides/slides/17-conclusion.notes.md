Say (about 20 s):

To conclude: reading each pair twice and averaging is what helped, and it works on models that are already trained. The training rule, our flip loss, was not shown to help.

[pause]

Let us finish with a quick demo.

---

Preparation (read before the talk, not aloud)

What this slide is for: one sentence the audience should remember, then hand over to the demo.

Background:
- What helped: averaging the two reads (symmetrized decoding) raised HardCons on every system, shown each time, with no training.
- What was not shown: the flip penalty in training (H6 contradicted), and averaging's gain on weighted F1 (H7 not supported).
- Bigger picture: training the small decoder with LoRA is the large effect (+0.549 weighted F1 over untrained), and it brings it to the encoder's level.
- Practical takeaway: if you need consistent answers in both orders, read both orders and average. It works on models that are already trained.

If asked:
Q: What would you change? A: More seeds, a wider lambda range, class weights for negatives, and the official test set when it is out.
