# Assignment 3 error analysis: English development set

## Provenance and limitations

The broad category families and denominators were specified in GitHub issue #25 before the final runs. The exact closed word lists and their implementation in `src/dico_nli/errors.py` were written on 3 December 2026, after the final predictions were available. We could not find an earlier committed implementation. Therefore the exact tags are retrospective and must not be described as fixed before the final results. This analysis is descriptive, uses the 660-row development set as the course test set, and does not retrain models. The final predictions come from `experiments/2026-11-25-decoder-final-track1/` and the DeBERTa predictions from `experiments/2026-09-29-deberta-base-track1/`; `config.json` records the data commit and execution command. Means and sample standard deviations use seeds 13, 42, and 1234.

Confusion rates use the gold instances eligible for each error: 380 directional instances for direction flips, 554 related instances for granularity and missed relation, and 106 negatives for spurious relation. Pair outcomes use 277 reversible pairs. Factor and subgroup rates divide errors by instances with each tag. Tags overlap, are simple token rules, and do not establish why an error occurred. A long pair has more than seven tokens across its two phrases. Raw per-seed counts and rates are in `tables/category_rates_per_seed.csv`; summaries are in `tables/category_rates.csv`.

## Confusion and pair outcomes

**Observation.** For symmetrized lambda 2, spurious relation errors occur on 0.333 +/- 0.014 of the 106 gold negatives; missed relations occur on 0.087 +/- 0.011 of 554 related instances. Granularity errors occur on 0.036 +/- 0.006 of those 554, and direction flips on 0.011 +/- 0.000 of 380 directional instances. It is wrong in all three seeds on 73 instances; DeBERTa has 80 stable errors (`tables/stable_errors.csv`). Of 277 reversible pairs, lambda 2 gets both directions right for a mean of 241, is consistent but wrong for 12, and is inconsistent with both directions wrong for 24 (`tables/category_rates.csv`).

**Interpretation.** Rates have different denominators and are not comparable as counts. Errors on the negative class remain common. The 24 inconsistent pairs on average arise when a reversible relation is predicted NEGATIVE_OTHER in both orders, which the official reversal rule treats as incompatible.

**Implication.** Report weighted F1, HardCons, class-specific errors and pair outcomes together; symmetric decoding does not establish that every pair follows the scorer's rule or that a consistent prediction is correct.

## Data factors and shortcuts

**Observation.** Among instances tagged by the rules, lambda 2 makes errors on 0.124 +/- 0.018 of the 97 numeral/quantifier instances, 0.183 +/- 0.008 of 229 preposition-difference instances, 0.199 +/- 0.011 of 139 one-word substitutions, and 0.065 +/- 0.019 of 186 containment instances. For the length cue, its errors are 0.069 +/- 0.004 on 282 agreeing instances, 0.333 +/- 0.115 on 10 misleading instances, and 0.230 +/- 0.016 on 368 uninformative instances. When both phrases were seen in train, the error rate was 0.060 +/- 0.015 of 67 instances; when neither was seen, 0.214 +/- 0.017 of 387.

**Interpretation.** Prepositions and single-word substitutions may change a relation despite high overlap. The pilot also discusses prepositions and near-synonymy, but these token tags are not manual semantic categories. Containment, length, and overlap are potential shortcuts and can also reflect real semantic evidence. The misleading-length group has only 10 instances; subgroup differences are descriptive, can be confounded, and are not causal evidence of reliance on a shortcut. Train/dev phrase reuse limits generalization claims; source metadata is unavailable for a source-stratified explanation.

**Implication.** Inspect the seeded examples and independently judged gold labels, and evaluate future data with less phrase overlap rather than attributing these differences to a single factor.

## Changes across systems

**Observation.** Per seed, changing from symmetrized lambda 0 to symmetrized lambda 2 corrects 12.3 +/- 5.8 previously wrong instances and introduces 10.3 +/- 1.5 new errors on average. Changing lambda 2 from single to symmetrized decoding corrects 26.0 +/- 2.6 and introduces 15.7 +/- 2.1 (`tables/changed_errors.csv`). For symmetrized lambda 2, a mean 24.0 reversible pairs receive a negative prediction; excluding reversed negatives during training reduces this to 16.0, but also reduces correct predictions on 106 gold negatives from 70.7 to 55.0 (`tables/negative_counts.csv`).

**Interpretation.** Changes are counted on the same dev instances and describe the observed predictions; these counts alone do not prove a mechanism or establish a statistically reliable improvement. The reversed-negative comparison shows a trade-off between negative answers on reversible pairs and recognizing actual negatives.

**Implication.** Consult the team's paired statistical comparisons before drawing performance conclusions, and inspect both false negatives and false positives when assessing the reversal assumption.

## Seeded examples, demo and ambiguity

`tables/examples.csv` samples up to two stable errors per category with seed 13; the one-line explanations describe the rule or label comparison, not a human semantic judgment. Categories overlap, so an example may appear more than once. `tables/demo_cases.csv` contains one seeded draw from each requested group. `tables/ambiguity_sample.csv` and the separate judge templates contain 40 seeded stable errors. Ahmad has accepted ratings in `tables/ambiguity_sample_ahmad_completed.csv`, prepared with AI assistance; Shaheer's independent ratings remain pending. The 40 instances correspond to 34 source pairs, so some reversed twins occur twice and an item-level bootstrap treats related judgments as independent. Shaheer must judge without viewing Ahmad's completed ratings; no agreement, kappa, or annotation-quality claim is available until both sets of answers exist. The agreement function and its bootstrap interval are tested on synthetic examples, not on fabricated judgments.

Update, 4 December 2026: Shaheer was unwell and did not rate the sample. The second set of ratings was drafted by an AI model (Claude), blind to the first set, in `tables/ambiguity_sample_claude.csv`, then reviewed and accepted by Fawwad. Both sets were prepared with AI assistance and accepted by an author; they are not two independent human annotations. The two sets agree on 29 of 40 items (0.725), with a linearly weighted kappa of 0.534 and an item-level bootstrap interval of 0.273 to 0.749 (`tables/ambiguity_agreement.json`). The first set has 7 clearly right, 29 arguable and 4 likely wrong; the second has 12, 22 and 6. This is descriptive; it does not estimate label noise.
