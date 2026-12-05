Say (about 45 s):

Here is our saved model, seed 13, on one pair: "A red and white double decker bus is parked" and "Parked white double decker bus". The gold label is forward entailment.

[pause]

Read in the given order, the model says forward, with 0.975. Read flipped, it says negative, with 0.868. So one read contradicts itself.

[pause]

Averaged, the answers become forward and backward: consistent, and right in both orders.

Thank you. We are happy to take questions.

---

Preparation (read before the talk, not aloud)

What this slide is for: show the whole idea on one real example.

Before the talk:
- Run replay mode for this pair: uv run python scripts/demo/dico_demo.py replay dico_phrasis_0000568__en-en__flipped
- Replay mode reads the saved probabilities of the trained model (seed 13); it needs no GPU and answers in seconds.
- A live run needs the trained adapter zip (kept by Fawwad, not in git) and takes about a minute on a laptop CPU to load the model. The recorded live output of the four demo cases is in the deliverable's demo folder, as a fallback.
- The case was not hand-picked: it is the seeded draw for "one read inconsistent, averaging fixes it" in the error analysis's demo cases.

Reading the slide:
- Left, phrase 1 then phrase 2: Forward 0.975. Right, flipped: Negative 0.868, Forward 0.081, Backward 0.049. Read alone, the two orders give Forward then Negative, which breaks the flip rule.
- Averaging (after swapping Forward and Backward in the flipped read): Forward 0.512, Negative 0.445, Backward 0.041, Equivalence 0.002. Forward wins narrowly, so the answers become Forward, then Backward when flipped: consistent and correct.
- Gold label: Forward. "A red and white double decker bus is parked" says more than "Parked white double decker bus".

If asked:
Q: The margin is small, isn't that luck? A: In this case it is narrow (0.512 against 0.445). The general result is over all 277 pairs and three seeds: averaging raises HardCons from 0.799 to 0.870.
Q: Why did the flipped read say Negative? A: We cannot say why for one case. It is a missed relation, a real relation answered Negative, which happens on 0.087 of the related examples; most of the model's remaining errors are about whether a relation holds at all.
