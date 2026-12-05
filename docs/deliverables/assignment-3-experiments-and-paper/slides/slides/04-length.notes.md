Say (about 25 s):

One thing we found in the data: the longer phrase often says more. In forward pairs the first phrase is longer 78 percent of the time, and in backward pairs the second phrase is longer 78 percent of the time.

So a model can score well just by counting words. That is a shortcut we kept an eye on.

---

Preparation (read before the talk, not aloud)

What this slide is for: show a shortcut in the data that a model could exploit, so the audience knows we were aware of it.

Background:
- The chart is from our Assignment 1 data analysis. For each gold label it shows how often the first phrase (premise) or the second (hypothesis) is longer.
- For Forward pairs the first phrase is longer 78% of the time; for Backward pairs the second phrase is longer 78% of the time. That makes sense: the phrase that says more usually has more words.
- So "pick the longer phrase as the one that says more" already gets many directional pairs right without understanding anything. Equivalence and Negative pairs are much more mixed, so length helps less there.
- In Assignment 1 a simple baseline built on surface features of the phrases with logistic regression reached 0.596 weighted F1, far above chance but far below the trained models. That shows roughly how far shallow cues go.

If asked:
Q: Did your model rely on length? A: We did not isolate length as a cause. What we can say is that direction errors are rare (about 1 in 100 directional examples), and most remaining errors are about whether a relation exists at all, where length helps little.
Q: Premise and hypothesis? A: The usual names for the first and second text in inference tasks; here simply phrase 1 and phrase 2.
