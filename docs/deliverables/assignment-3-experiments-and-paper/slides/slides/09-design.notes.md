Say (about 30 s):

We compare four systems: a DeBERTa encoder as the baseline, the Qwen decoder with no training, the decoder trained with LoRA, and the same decoder with the flip loss added. Lambda was chosen on validation data only.

Every system runs with three seeds. We call a difference shown only when all three seeds agree on its direction and the gap is larger than the spread between seeds.

---

Preparation (read before the talk, not aloud)

What this slide is for: show what was compared and the rule for calling a difference real. The rule is what makes the later "not shown" statements honest.

Background:
- Four systems: DeBERTa-v3-base (encoder baseline); Qwen2.5-1.5B without training (zero-shot); Qwen with LoRA training at lambda 0; Qwen with LoRA and the flip penalty (lambda 2, the proposed system).
- Lambda was chosen by a fixed rule: the value with the best average weighted F1 on validation data, which is 20% of the training file held out, keeping both orders of a pair together. The development set played no part. Lambda 2 won, but it is the top of the grid and the four values were within 0.008 of each other, so the choice is weak.
- Every trained system ran with three seeds (13, 42, 1234). Training: 3 epochs, learning rate 2e-4, 16 pairs per step, one NVIDIA L4 GPU per job; 32 jobs in all, none failed, and a rerun of three jobs reproduced their outputs exactly.
- Decision rule: for each seed we compute the difference between two systems and its 95% interval by bootstrap (resampling the pairs 10,000 times). A difference is "shown" only if all three intervals are on the same side of zero AND the average difference is larger than the spread between seeds. Otherwise it is "not shown", which means the data cannot separate the systems, never that there is no effect.
- The slide subtitle says the same in short: every seed's interval clears zero, and the gap beats the seed spread.

If asked:
Q: Why only three seeds? A: Compute budget. It is a stated limitation and the first next step.
Q: Isn't this rule very strict? A: Deliberately. It requires every seed to agree, and we apply no correction for making 82 comparisons, so strictness protects against false positives.
Q: What does non-inferior mean? A: Every interval's lower end is above -0.02, so the system is at most slightly worse.
