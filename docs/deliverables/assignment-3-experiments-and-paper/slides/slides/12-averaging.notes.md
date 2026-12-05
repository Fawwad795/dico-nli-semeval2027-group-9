Say (about 25 s):

The clearest result is averaging. For our trained model, HardCons goes from 0.799 with one read to 0.870 with averaging, and that gain is shown for every seed.

It needs no extra training, and a restricted form of it also raised HardCons for the DeBERTa encoder.

[pause]

Weighted F1 rises a little too, but that gain is not shown.

---

Preparation (read before the talk, not aloud)

What this slide is for: present the clearest positive result.

Background:
- For the proposed system, HardCons goes from 0.799 (one read) to 0.870 (averaged): +0.071, shown on every seed. Seed spreads are plus or minus 0.014 and 0.013.
- SoftCons also rises (+0.095, shown), but that is guaranteed by averaging, so it is not evidence.
- Weighted F1 rises by +0.016, but that is not shown. So averaging mainly fixes pairs that were right in one order and wrong in the other, turning them into pairs right in both.
- It worked on every system we tried it on, HardCons rising each time: including DeBERTa, where a restricted form (twin-only) raised HardCons by +0.023, shown.
- It needs no training: just two reads per pair at prediction time.
- Our guess, not tested: when the two reads disagree, the more confident one is more often right, and averaging lets it win.

If asked:
Q: Why is SoftCons not 1.0 after averaging? A: The official scorer counts a Negative answer on a reversible pair as inconsistent, so SoftCons after averaging equals one minus the share of reversible pairs answered Negative.
Q: What does it cost? A: Two forward passes per prediction instead of one.
