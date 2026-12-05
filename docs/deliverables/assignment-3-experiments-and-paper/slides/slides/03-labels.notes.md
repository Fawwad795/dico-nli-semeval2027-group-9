Say (about 20 s):

Every pair gets one of four labels. Equivalence: same meaning. Forward: the first phrase says more. Backward: the second says more. Negative or other: anything else.

When a pair is flipped, Equivalence stays, forward and backward swap, and we assume Negative stays Negative.

---

Preparation (read before the talk, not aloud)

What this slide is for: name the four labels once, in plain words, and state the flip rule for each.

Background:
- Equivalence: both phrases mean the same, so each entails the other. Forward: the first entails the second. Backward: the second entails the first. Negative or other: none of these holds.
- Flip rule: Equivalence stays Equivalence; Forward and Backward swap; for Negative we assume it stays Negative.
- Label counts. Training file: 3,042 examples (Equivalence 802, Forward 881, Backward 881, Negative 478). Development set: 660 examples (174, 190, 190, 106). Negative is the smallest class in both, and later it turns out to be the hardest.
- Why "assume" for Negative: the organizers give no reversed copy of the negative pairs, so the data never confirm that a flipped negative stays negative. This is our own assumption, and slide 12 tests what happens without it.

If asked:
Q: Could a flipped negative become something else? A: In principle yes, which is why we call it an assumption and ran an ablation without it.
Q: Why are Forward and Backward exactly equal in count? A: Because every directional pair appears in both orders, one Forward example always has a matching Backward one.
