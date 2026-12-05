Say (about 30 s):

Now our own hypothesis, and it failed. We expected the flip loss to raise SoftCons. With one read, HardCons is 0.781 without the loss and 0.799 with it, but neither that gap nor the SoftCons gap is shown.

[pause]

To be clear: not shown means we cannot tell them apart with three seeds. It does not mean the loss has no effect.

---

Preparation (read before the talk, not aloud)

What this slide is for: report that our own hypothesis failed, plainly.

Background:
- Hypothesis H6 said the flip penalty would raise SoftCons in a single read without hurting weighted F1. Comparing lambda 2 with lambda 0, one read: SoftCons +0.016, but all three intervals include zero (seed 42's lower end is exactly 0), so not shown. HardCons: 0.781 without the penalty, 0.799 with it (+0.018), not shown either. Weighted F1 was non-inferior, so the penalty did no harm.
- Spreads on the slide: plus or minus 0.004 and 0.014.
- "Not shown" means three seeds cannot separate the two. It does not prove the penalty does nothing.
- Our untested explanation: training on both orders already teaches most of the flip rule, which leaves the penalty little to add.

If asked:
Q: Would a larger lambda help? A: Possibly; lambda 2 was the top of the grid we fixed in advance, and the validation curve was flat. A wider range is a listed next step.
Q: Then why keep the penalty in the proposed system? A: The system was fixed before seeing development results; changing it afterwards would mean choosing on our test data.
