Say (about 30 s):

Our evidence is small. We scored on one set, the development set, because the official test set is released on 10 January 2027. We used three seeds, and the chosen lambda sits on the edge of our grid. Negatives are the weakest label.

Each limit points to a next step: the official test set, more seeds and a wider lambda range, and class weights for the negatives.

---

Preparation (read before the talk, not aloud)

What this slide is for: state the limits before anyone else does, each with its fix.

Background:
- One test set: the development set doubled as our test set, because the official test set is released on 10 January 2027. Nothing was chosen on it, but no second set confirms the results.
- Small numbers: 277 reversible pairs, so one pair moves a consistency score by 0.0036, and only three seeds.
- Lambda 2 sits at the top edge of the grid, with the validation curve flat: the choice is weakly determined.
- Negatives are the weakest label for every trained system (Negative F1 about 0.61 against 0.82 to 0.89 for the other labels). Class weighting was planned but not run.
- Others in the paper: 22% of development phrases also occur in the training file; English only; one decoder family and one encoder; the Negative-stays-Negative assumption.
- Next steps on the slide: the official test set; more seeds and a wider lambda range; class weights for negatives.

If asked:
Q: Why not use part of the training data as a test set? A: We used it for validation (choosing epochs and lambda); a third split would have shrunk training further. The official test set is the proper check.
