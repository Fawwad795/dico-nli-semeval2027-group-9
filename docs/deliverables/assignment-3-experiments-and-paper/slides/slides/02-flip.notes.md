Say (about 25 s):

Here is one pair from the development set. Phrase one, "in a lush green field", says more than phrase two, "in the field". So phrase one entails phrase two. That is forward entailment.

[pause]

Now flip the order. The same two phrases, swapped, must get the mirror label: backward entailment. The task scores every pair in both orders.

---

Preparation (read before the talk, not aloud)

What this slide is for: make the flip rule concrete with one real pair before any terminology.

Background:
- "Entails" means: if phrase 1 is true, phrase 2 must also be true. Anything "in a lush green field" is certainly "in the field", so phrase 1 entails phrase 2 (forward entailment).
- The reverse does not hold: something "in the field" need not be in a lush green one. So when the order flips, the correct label becomes backward entailment: now the second phrase is the one that says more.
- This pair was drawn at random, with a fixed seed (13), from the development set, so we did not hand-pick a convenient example.
- In the data, every pair that has a direction appears in both orders. The development set has 277 such reversible pairs.

If asked:
Q: What is the development set? A: The labelled set the organizers released for checking systems, 660 examples in English. We used it as our test set because the official test set is only released on 10 January 2027. Nothing in our system was chosen by looking at it.
Q: Is "lush" really making a difference? A: Yes: "lush green" adds information, so phrase 1 is more specific. More specific entails less specific.
