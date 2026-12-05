Say (about 30 s):

The official scorer reports three numbers. Weighted F1 asks: are the answers right? SoftCons asks: do the two orders agree? HardCons asks: are both orders right?

[pause]

Here is why one number is not enough. A system that always says Equivalence agrees with itself every time, so its SoftCons is a perfect 1.0. But its weighted F1 is 0.110. Consistent, and mostly wrong. So we never report consistency on its own.

---

Preparation (read before the talk, not aloud)

What this slide is for: explain the three official scores and why consistency alone is misleading. This is the most important definitions slide; take it slowly.

Background:
- Weighted F1: correctness. F1 combines precision (how often a predicted label is right) and recall (how many of the true cases are found). It is computed per label and averaged, weighted by how many examples each label has. 1.0 is perfect.
- SoftCons: the share of reversible pairs whose two answers fit the flip rule, whether or not they are right. Note: the official scorer counts a Negative answer on a reversible pair as not fitting the rule.
- HardCons: the share of reversible pairs answered correctly in both orders. This is the strict one: consistent and right.
- The trap: a system that always answers Equivalence is perfectly consistent (SoftCons 1.000) but its weighted F1 is 0.110. Its HardCons is 0.314 because 87 of the 277 reversible pairs really are Equivalence pairs, and those it gets right in both orders (87 / 277 = 0.314).
- So we always report SoftCons together with weighted F1 and HardCons, and we judge methods on weighted F1 and HardCons.

If asked:
Q: Why weighted rather than plain F1? A: It is the organizers' official metric; weighting by label size means common labels count more.
Q: Which metric matters most to you? A: HardCons and weighted F1, because SoftCons can be raised without being right.
