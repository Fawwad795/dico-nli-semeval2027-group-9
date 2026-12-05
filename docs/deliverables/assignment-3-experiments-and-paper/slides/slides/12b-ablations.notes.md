Say (about 30 s):

Two variants changed other scores. First, we trained without the reversed negative pairs. HardCons with averaging went up, from 0.866 to 0.894, but the F1 of the negative label dropped from 0.610 to 0.532.

[pause]

Second, answering with label words instead of letters. Trained, words scored 0.854 against 0.839, which is not shown. Untrained, words did worse: 0.359 down to 0.254. We had chosen our system before these runs.

---

Preparation (read before the talk, not aloud)

What this slide is for: two variants that changed something other than what they were meant to.

Background:
- Variant 1, without reversed negatives: we removed the assumption that a flipped Negative stays Negative from training (for negative pairs, no flipped copy and no agreement penalty). At lambda 0, averaged HardCons rose from 0.866 to 0.894 (shown higher), but the F1 of the Negative label, one read, fell from 0.610 to 0.532 (shown lower).
- Why both happen: these models answer Negative less often (about 84 to 87 Negative answers instead of 115 to 120). Fewer Negative answers means fewer reversible pairs lost to a Negative answer, so HardCons rises, but more true negatives are missed, so Negative F1 falls.
- Caveat: removing reversed negatives also removes training examples, so this does not isolate the assumption itself.
- Variant 2, label words: the prompt names options with words (Equivalence, Forward, Backward, Other) instead of letters. Trained, averaged weighted F1 is 0.854 against 0.839 with letters: not shown. Untrained, words are worse: 0.359 down to 0.254 averaged (a single run, so one interval decides). The format matters only before training.
- The words variant has the highest weighted F1 of all trained systems, but we had fixed our system before these runs; switching now would be choosing on test data.

If asked:
Q: Did you test model size? A: Yes, a 0.5B model. It is in the paper; the size effect was too uncertain to read.
