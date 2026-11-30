# Findings: results, ablations and secondary measures, track 1

Built by `notebooks/assignment-3/03_results_and_ablations.ipynb` from the final decoder runs (`experiments/2026-11-25-decoder-final-track1/`), the DeBERTa-v3-base probabilities of Assignment 1 and the trivial and feature-based baselines. Every number below is in `tables/` and names its row there. Dev doubles as our test set; nothing here was used to choose anything. The lambda was chosen on validation before any dev file was fetched (lambda 2, `lambda_selection.json` of the input folder); `dico_nli.results.select_lambda` applied to the recorded validation means returns the same value.

## What was computed

- **84 prediction sets** (36 system families and decodings). For every one, weighted F1, SoftCons and HardCons computed by `dico_nli.results.metric_value` equal the official scorer's output. The 9 new sets (twin-only symmetrized decoding of DeBERTa and of the decoder at lambda 0 and 2, deviation D2) were scored with the official scorer and are in `predictions/` and `scores/`.
- **Comparisons** follow the decision rule fixed in issue #25: A minus B matched by seed, a paired bootstrap 95 % interval per seed (10,000 source-pair resamples, seed 13), the exact McNemar test per seed, and the verdict of `dico_nli.results.verdict` with the 0.02 margin. The two interaction rows use one four-system bootstrap per seed (`bootstrap_contrast`, weights 1, -1, -1, 1).
- **82 verdicts were computed** (`config.json`, `verdicts_computed`), over `hypotheses.csv` and `ablations.csv`; some comparisons appear in both tables. No correction for multiple comparisons was applied. The slice comparisons in `subgroups.csv` are descriptive and carry no verdict.
- **Bootstrap speed.** `bootstrap_contrast` draws the same resamples as `stats.bootstrap_difference` and gives the same numbers (a unit test checks equality; on dev at 10,000 resamples both give identical intervals for HardCons and agree to 1e-15 on weighted F1), but scores all resamples as matrix products. One call takes about 0.04 s instead of 6 to 13 s, so the whole notebook runs in about 20 s at the full resample count. The on-disk cache the issue asked for was therefore not needed and was not built.

## Hypotheses

| Hypothesis | Status | Evidence (`tables/hypotheses.csv`) |
|---|---|---|
| H4: zero-shot far below DeBERTa on all three scores | Supported | Zero-shot minus DeBERTa, single pass: weighted F1 -0.539 ± 0.015, SoftCons -0.733 ± 0.010, HardCons -0.723 ± 0.013, all shown lower |
| H5: LoRA lambda 0 recovers most of the weighted F1 gap; its single-pass SoftCons stays below the encoder's | Supported | (a) r = 0.997, 1.031 and 1.027 for seeds 13, 42 and 1234, every seed at least 0.5. (b) SoftCons -0.075 ± 0.015, shown lower |
| H6: the consistency term raises single-pass SoftCons without lowering weighted F1 | Contradicted under the pre-registered criterion: SoftCons not shown higher | Lambda 2 minus lambda 0, single: SoftCons +0.016 ± 0.011, intervals for seeds 13, 42 and 1234 [-0.018, +0.025], [+0.000, +0.052], [-0.015, +0.052], all including zero (seed 42's lower bound is exactly 0), not shown; weighted F1 +0.007 ± 0.012, non-inferior |
| H7: symmetrized decoding raises HardCons and weighted F1, not only SoftCons | Not supported: HardCons rises, weighted F1 is not shown | Proposed system, symmetrized minus single: HardCons +0.071 ± 0.012 shown higher, SoftCons +0.095 ± 0.004 shown higher, weighted F1 +0.016 ± 0.007 not shown (two of three intervals include zero) |

"Not shown" means the data do not separate the systems. It is not evidence of no effect.

## Observations

1. **The research question.** The proposed system (lambda 2, symmetrized) minus DeBERTa single pass: weighted F1 +0.032 ± 0.023, HardCons +0.060 ± 0.024, both not shown, because one seed's interval includes zero in each (seed 13). HardCons is non-inferior. Single-pass LoRA at lambda 0 against DeBERTa: weighted F1 +0.010 ± 0.010, not shown, and not non-inferior. Means: DeBERTa 0.807 / 0.877 / 0.810 (weighted F1 / SoftCons / HardCons), proposed system 0.839 / 0.913 / 0.870 (`main_results.csv`).
2. **Symmetrized decoding is the component that moves consistency.** For both lambda 0 and lambda 2 it raises HardCons by 0.085 ± 0.004 and 0.071 ± 0.012 (shown) and leaves weighted F1 at +0.019 and +0.016 (not shown, non-inferior). For the zero-shot model, a single run, it raises weighted F1 by 0.092 and HardCons by 0.296 (both shown). Symmetrized SoftCons stays below 1 (0.913 ± 0.011 at lambda 2) because the official scorer counts a NEGATIVE_OTHER answer on a reversible pair as incompatible: 24.0 ± 3.0 reversible pairs are answered NEGATIVE_OTHER after symmetrization (`secondary.csv`).
3. **The consistency term does not separate from lambda 0.** No metric of lambda 2 minus lambda 0 is shown in either direction at single pass (ablations row 2). Lambda 2 is the edge of the grid and its validation mean is inside the seed spread of the others (`f2_validation_vs_lambda.pdf`).
4. **Removing the reversed negatives lowers NEGATIVE_OTHER F1.** At lambda 0 single pass: -0.078 ± 0.010, shown lower; at lambda 2 and under symmetrized decoding the mean is between -0.050 and -0.068 but one interval includes zero, so not shown. The same runs answer NEGATIVE_OTHER less often (84.3 to 87.0 predictions against the gold 106, against 114.7 to 119.7 with the copies) and their HardCons is higher by 0.025 to 0.039 (shown only at lambda 0 symmetrized, +0.028 ± 0.002). This is the change in what the model trains on (the negatives lose their reverse terms), not a pure test of the reversal assumption.
5. **Label words do not change the trained system but hurt zero-shot.** At lambda 2, words minus letters: weighted F1 +0.014 ± 0.009 (single) and +0.015 ± 0.003 (symmetrized), not shown, non-inferior. Zero-shot: -0.032 (single, not shown) and -0.106 (symmetrized, shown lower). The interaction contrast under symmetrized decoding is -0.120 ± 0.003, shown lower: the label format matters before adaptation and not after it, as far as these runs separate.
6. **Model size.** Neither interaction contrast for size (HardCons, weighted F1, either decoding) is shown and none is equivalent within 0.02; the intervals span about ±0.03 to ±0.05. The data cannot say whether the lambda effect depends on size. The 0.5B model is lower than the 1.5B one at both lambdas (0.805 against 0.839 symmetrized weighted F1 at lambda 2).
7. **DeBERTa under twin-only symmetrization.** HardCons +0.023 ± 0.009 and SoftCons +0.041 ± 0.016, shown higher; weighted F1 -0.003 ± 0.003, equivalent within 0.02. The decoding gain in HardCons holds for the encoder, at about a third of the decoder's size (+0.071 ± 0.012 for lambda 2 under the same twin-only variant).
8. **NEGATIVE_OTHER stays the weakest label** for every trained system (F1 0.605 ± 0.024 for lambda 2 single, against 0.822 to 0.886 for the other three labels, `main_results.csv`), and direction confusions are rare once trained (2 to 3 per direction per seed for LoRA, against 156 BACKWARD answered FORWARD for zero-shot single pass).
9. **Subgroups (descriptive).** The proposed system's advantage over DeBERTa is concentrated in short and medium pairs and in pairs with no phrase seen in train; on long pairs the two are close (weighted F1 0.740 ± 0.042 against 0.751 ± 0.014). Both score about 0.94 weighted F1 on the 67 instances whose two phrases occur in train, against 0.75 to 0.79 on the 387 with neither, so train overlap inflates the absolute scores of both. The 10-instance misleading-cue slice is too small to read.

## Interpretation

The evidence supports a narrower claim than Assignment 2 proposed. Adapting the decoder with LoRA closes the gap to the encoder on weighted F1, and symmetrized decoding, not the consistency term, is what lifts HardCons above the encoder's on average. Whether the proposed system beats DeBERTa is not shown under our rule: one seed's interval includes zero on both deciding metrics. The training-time consistency term at the chosen weight is not separable from lambda 0 with three seeds and 277 reversible pairs.

## Implications

- The paper's headline should be the decoding step, reported as raising HardCons and SoftCons with weighted F1 non-inferior, and the H6 and H7 criteria reported as failed where they fail.
- The NEGATIVE_OTHER label is the main remaining error source and the reason symmetrized SoftCons is below 1. Class weighting (deviation D10) is the next experiment that follows from this.
- More seeds, or a larger evaluation set once the official test set is released (10 January 2027), are needed before any lambda claim.

## Caveats

- `config.json` records `repo_dirty: true` because the notebook ran on the branch before its outputs were committed.
- Lambda 0 appears in `f2_validation_vs_lambda.pdf` for reference; it is not in the selection grid.
- Zero-shot systems were scored once; their comparisons have one interval and are marked "single run".
