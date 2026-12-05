# Assignment 3: Experiments, analysis and research paper

Due Friday 4 December 2026, 11:59 PM.

The professor's brief is `Assignment_3_Experiments_Analysis_and_Research_Paper.pdf` in this folder (received 2026-11-23). It replaces the course's generic list. Its core principle: the project is judged on the quality of the evidence for what works, why, where it fails and how reliable the result is, not on its best score.

Topic: SemEval-2027 Task 2, DiCo-NLI, English Track 1. We execute the protocol fixed in the Assignment 2 report (`../assignment-2-approach-and-design/`): Section 7 and Appendix D for the protocol, Section 5 and Appendix C for the seven ablations, Section 11 and Appendix F for the run list. Every deviation from that protocol is named in the paper with its reason. Optional after the course: submit to the official evaluation window (10 to 31 January 2027) and write a SemEval system paper.

Every number reported here traces to a folder under `experiments/` with its seed, data commit, config and command. Model and lambda selection use the grouped validation split of train, never the development set.

## Brief requirements

Tick an item when it lands on `main`. An item the topic makes inapplicable is noted with the reason.

### 1. Completed experiments
- [x] All primary comparison systems and the proposed system run
- [x] Planned ablations run, important experiments repeated over seeds 13, 42 and 1234
- [x] Official scorer used unchanged; official and secondary metrics reported
- [x] Predictions, checkpoints, logs, configurations and experiment summaries preserved
- [x] Final configurations, splits, preprocessing, model settings, seeds, hardware and computational cost reported
- [x] Every deviation from the Assignment 2 protocol explained

### 2. Results and statistical analysis
- [x] Measurement separated from interpretation; tables for exact comparisons, figures for trends and trade-offs
- [x] Mean and variation over repeated runs
- [x] Consistent rounding and identical evaluation procedures
- [x] Statistically or practically meaningful differences identified (confidence intervals, standard deviations, significance tests)
- [x] Whether conclusions hold across seeds, subsets and evaluation measures

### 3. Ablation and error analysis
- [x] Each ablation's hypothesis restated and compared with the observed result
- [x] Components that contribute consistently, weakly or negatively identified
- [x] Interactions between components discussed
- [x] Genuine effects distinguished from variance, leakage or changes in data coverage
- [x] Error categories defined before examples are selected
- [x] False positives and false negatives analyzed per label
- [x] Failures related to linguistic, semantic, source and annotation factors
- [x] Representative examples with target, prediction and explanation
- [x] Error categories quantified
- [x] Annotation ambiguity, label noise, shortcuts and dataset artifacts discussed

### 4. Comparison with baselines and relevant work
- [x] Proposed method compared with simple, classical and pretrained baselines
- [x] Whether shared-task comparisons use the same split, metric and conditions
- [x] Literature results compared only when datasets, labels and protocols align
- [x] Accuracy, interpretability, efficiency and resource trade-offs
- [x] Each comparison marked direct, approximate or not comparable

### 5. Findings and discussion
- [x] Strongest empirical finding and its evidence
- [x] Which design choices mattered most, and under what conditions
- [x] Unexpected and negative results discussed
- [x] Observed results separated from hypotheses about their causes
- [x] Limitations, threats to validity, compute constraints, generalization risks
- [x] Concrete next steps that follow from the findings

### 6. Research-paper report (LaTeX, BibTeX, source in `docs/paper/`)
- [x] 1 Title and abstract
- [x] 2 Introduction and research questions
- [x] 3 Related work
- [x] 4 Task and dataset
- [x] 5 Proposed method
- [x] 6 Experimental setup
- [x] 7 Results
- [x] 8 Ablation and error analysis
- [x] 9 Comparison with relevant work
- [x] 10 Discussion and limitations
- [x] 11 Conclusion and future work
- [x] 12 References
- [x] Maths where appropriate, labelled tables and figures, cross-references, explicit research questions or hypotheses

### 7. Presentation and demo
- [x] Slides: problem and task formulation; data, observations and research questions; approach and architecture; experimental design and comparison systems; results, ablations and error analysis; findings, limitations and future work; a clear conclusion
- [x] Demo of the complete input-to-output workflow, with successful and failure cases
- [x] Demo explains model output and evaluation behaviour, and states whether it uses a live model, a saved checkpoint or scripted examples
- [x] Fallback recording or screenshots
- [x] No private data, credentials or unavailable external services in the demo

### 8. Reproducibility package
- [x] Source code for preprocessing, training, inference and evaluation
- [x] Configuration files and environment or dependency information
- [x] Data-split definitions and instructions for obtaining the permitted data
- [x] Saved predictions, logs and result tables
- [x] Model checkpoint, or a documented redistribution limitation
- [x] README describing execution order and expected outputs
- [x] Presentation slides and demo materials

### Brief items the topic makes inapplicable

- **Large regression errors and poor generation outputs (3.2).** The task is four-way classification, and the decoder scores four label tokens without generating text. False positives and false negatives per label cover the same ground.
- **Interactions with modalities, and acoustic or speaker factors (3.1, 3.2).** One text modality, no audio.
- **Interactions with preprocessing (3.1).** Phrases enter the prompt as released, with no preprocessing variants to interact. Interactions between model components (training loss and decoding) are analyzed.

## Submission checklist (from the brief)

- [x] Completed primary experiments
- [x] All comparison systems reported
- [x] Ablations completed and interpreted
- [x] Quantitative error analysis with representative examples
- [x] Comparison with baselines and relevant work
- [x] Official and secondary metrics reported consistently
- [x] Repeated-run or statistical reliability analysis where feasible
- [x] Clear findings, limitations and threats to validity
- [x] Paper-style LaTeX/Overleaf report
- [x] Reproducibility package with code, configurations and results
- [x] Presentation slides
- [x] Working demo or recorded fallback
- [x] Consistent references, tables, figures and cross-references

## Status notes (4 December 2026)

Every item above is on `main` or in the final-assembly pull request. Four items are met with a caveat, stated here and in the paper:

- **Error categories defined before examples are selected.** The category families were fixed in the plan before the final runs; the exact word lists were written on 3 December, after the final predictions existed (deviation D11 in the paper). The examples and demo cases are seeded draws.
- **Annotation ambiguity.** The 40-item sample was rated twice. Each set was prepared with AI assistance and accepted by a different author, so they are not two independent human annotations, and the paper reads the agreement as descriptive only.
- **Fallback recording or screenshots.** `demo/` holds the full terminal output of four live runs on the final adapter, each rendered as an image, and a replay transcript. No screen recording was made.
- **Presentation.** The date and slot length were not confirmed with the professor, and no timed team dry run was held. The slides assume 7 to 8 minutes.

The paper is `SemEval_Task2_DiCo_NLI_Group_9_Assignment_3.pdf` in this folder (ten pages of main text, the references on page 11, then one-column appendices), built from `docs/paper/`.
