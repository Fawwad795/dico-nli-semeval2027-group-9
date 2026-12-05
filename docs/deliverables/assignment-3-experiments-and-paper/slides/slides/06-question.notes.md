Say (about 20 s):

That gives our question. We train a small decoder model with an extra rule that pushes the two orders to agree.

Does that rule make the answers right, or only consistent? And how close can a small adapted decoder get to a trained encoder?

---

Preparation (read before the talk, not aloud)

What this slide is for: state the research question the rest of the talk answers.

Background:
- An encoder (here DeBERTa-v3-base) is a model built to read and classify text; it is the standard strong choice for this kind of task. It was our baseline from Assignment 1.
- A decoder (here Qwen2.5-1.5B-Instruct) is a chat-style text-generating model, the family behind modern AI assistants. A pilot study on this kind of data found decoder models were less consistent than encoders.
- Our question, as in the paper: can a small adapted decoder reach a fine-tuned encoder on weighted F1 and HardCons, and does enforcing the flip rule make answers more correct, or only more self-consistent?
- We fixed our hypotheses (H4 to H7 in the paper) and the decision rule before the final runs, so the results could not be fitted to the expectations.

If asked:
Q: Why use a decoder at all if encoders are strong? A: Decoders are what most current AI systems are built on; the pilot found they lag on consistency, so we tested whether building the flip rule in closes that gap.
Q: How small is small? A: 1.5 billion parameters, and we train only 0.28% of them.
