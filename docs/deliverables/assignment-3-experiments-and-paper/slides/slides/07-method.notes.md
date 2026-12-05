Say (about 30 s):

Our method has two parts. In training, the model reads each pair in both orders. We line up the two answers, so forward in one order matches backward in the other, and an extra loss term, weighted by lambda, pulls them together.

[pause]

At prediction time we again read both orders, align the answers and average them. The paper calls this symmetrized decoding.

---

Preparation (read before the talk, not aloud)

What this slide is for: explain the two places where the flip rule enters: training and prediction.

Background:
- Input: the two phrases go into one fixed prompt that lists the four relations as options A to D and asks for one letter. We do not let the model write text; we read its probabilities for the four letters directly. One pass gives a probability for each label.
- Model: Qwen2.5-1.5B-Instruct with all its own weights frozen. We train only small add-on matrices called LoRA adapters (rank 16) in the attention layers: 4,358,144 parameters, 0.28% of the model.
- Training (steps 1 to 3 on the slide): every pair is scored in both orders. "Align" means we swap Forward and Backward in the flipped answer so both answers speak about the same order. The loss has three parts: being right in order 1, being right in order 2, and lambda times a penalty for the two aligned answers disagreeing. The penalty is the Jensen-Shannon divergence, which is zero when the two probability lists are identical and needs no gold label.
- With lambda 0 there is no penalty: that is plain training on both orders, our closest comparison system.
- Prediction (step 4): read both orders, align, average the two probability lists, pick the highest. This is symmetrized decoding. It costs two passes instead of one and needs no extra training.
- Averaging guarantees the two answers fit the flip rule (with Negative staying Negative), so it raises SoftCons by construction. That is why SoftCons cannot be our evidence for it.

If asked:
Q: What is LoRA? A: A way to fine-tune a large model cheaply: the original weights stay fixed and small low-rank matrices are trained alongside them.
Q: What is lambda? A: The weight of the agreement penalty in the loss. We tried 0.25, 0.5, 1 and 2, and chose 2 on validation data.
Q: Why read letters and not generate text? A: One forward pass gives a full probability for every label, with no sampling and nothing to parse.
