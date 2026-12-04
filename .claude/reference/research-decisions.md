# Research decisions

> Dated design decisions with reasons, newest at the bottom, plus the list of things still open. A decision here is the reason a later session does not re-argue it.

## 2026-09-28: repository layout and placeholder package

Decided before the topic, so the harness and the assignment folders exist from day one:

- One Python package, `src/llm_project/`, guarded by the tests-first hook. The name is a placeholder; it is renamed in one commit once the topic is chosen (package directory, `pyproject.toml` name, the hook's `GUARDED` pattern, `test-hooks.py` fixtures, `testing.md`).
- Three test tiers, `unit`, `integration`, `regression`. No topic-specific tier until the topic needs one.
- Deliverables live under `docs/deliverables/<assignment slug>/`; research notes under `docs/research/`; the paper under `docs/paper/`.
- `experiments/` is committed and holds config, seed, command, and promoted results; `artifacts/` is gitignored and holds raw outputs; `datasets/` commits metadata only.
- Branch areas are `assignment-1`, `assignment-2`, `assignment-3`, `harness`, `fix`, `docs`, `exp`, mirroring the assignments (renamed from `a1` to `a3` on 2026-09-29 because the short form was ambiguous; deliverable and notebook folders follow the same names).
- pytest is the only dependency until the topic justifies more. Every addition is a team decision because `uv.lock` is shared.

Why: the harness rules (tests first, plan first, reproducible runs) only bite if the paths they guard exist before the first line of research code.

## 2026-09-29: topic is SemEval-2027 Task 2, DiCo-NLI

Chosen from the SemEval-2027 task list and the ICASSP 2027 grand challenges after reading every task page.

- **What it is.** Given an ordered phrase pair, predict EQUIVALENCE, FORWARD_ENTAILMENT, BACKWARD_ENTAILMENT, or NEGATIVE_OTHER. The pair also appears reversed, and the metrics SoftCons and HardCons score whether the two predictions are compatible. Tracks: English, Spanish, Basque, mixed. Course scope starts with English.
- **Why this one.** Train and dev data were downloadable on the day of the decision (3,042 train, 660 dev per track, CSV), the official scorer ships in the repository, and the organizers publish pilot baselines (DeBERTa-v3-base: weighted F1 0.75, SoftCons 0.84, HardCons 0.79; decoder-only OPT-125M far lower at 0.61). So A1's baseline is a reproduction with a known target. The consistency requirement is a real, measurable LLM-reliability question that fits two months. The agentic, tool-calling, steering, retrieval, and multimodal tasks are where most teams will go; a phrase-level NLI task with a Basque track is not.
- **Rejected.** RETECO (1.67M-document corpus, obvious RAG pick), CLaS (must run Llama-3.1-8B, evaluation on the organizers' side, no dates), AgentRisk (no data), VAKRA (executable tool environments), MMCultureQA and Multimodal Framing (audio or images), StereoQueerEval (data agreement, most obvious classification task), Par-PARSEME (ranked by manual native-speaker judgment in 13 languages the team cannot reproduce), ComPartMENT and Semantic Change (data and metrics unverifiable on CodaBench at decision time). Every ICASSP challenge is signal processing.
- **Evaluation split.** The official test set is released 10 January 2027, after Assignment 3. The dev set is the course test set; model selection uses a held-out slice of train, never dev. Stated in Assignment 1.
- **Research question, working form.** How can a decoder LLM be made direction-consistent on fine-grained NLI, and at what cost in weighted F1, compared with a fine-tuned encoder? Candidate mechanisms for A2: pair-swap augmentation, a consistency loss, symmetric prompting, LoRA on a small instruct model. The exact wording is settled in A1.
- **Compute.** Modal is primary: Starter plan, $30 free compute per workspace per month (a card must be on file before a GPU function will run, found 2026-09-29; the credit still covers the cost); one workspace per teammate, so four accounts held by four people and no multi-accounting. Azure for Students was checked and rejected: the subscription is capped at 3 vCPUs with no GPU quota and no quota increases (Microsoft staff, 2025), and self-service sign-up from Pakistan appears blocked (Microsoft Q&A, Nov 2025 and Feb 2026); NUST has no public institutional arrangement. Free Colab T4 is the fallback for the encoder baseline. Modal for Academics (up to $10k) is worth one application, not a plan.
- **Professor's working notes** (black-box then white-box, five-facet EDA, ML and DL baselines, PDF plots, Overleaf report by email) are recorded in `assignments.md` and shape A1.

## 2026-09-29: package renamed to `dico_nli`

The placeholder `llm_project` became `src/dico_nli/` (distribution name `dico-nli`) before any module existed, so no test path or import ever had to change. Done as one unit: package directory, `pyproject.toml` and `uv.lock`, the tests-first hook's `GUARDED` pattern and its fixtures in `test-hooks.py`, and every reference to the path in the kernel, the reference library, and the READMEs. The GitHub repository is `dico-nli-semeval2027-group-9`; the import name is the short form because the group number is not part of the code.

## 2026-09-29: research question settled with the Assignment 1 baselines

Wording (also in `docs/deliverables/assignment-1-problem-and-baseline/a1-notes.md`): on fine-grained phrase NLI, do systems achieve directional consistency by representing the relation between the two phrases, or by exploiting surface asymmetries such as length and lexical containment, and how much of a fine-tuned encoder's weighted F1, SoftCons and HardCons does a cue-only model recover? Hypotheses: H1, a cue-only model reaches a large share of the encoder's SoftCons because its cues are symmetric or sign-flipping under reversal; H2, the encoder's advantage concentrates in HardCons and on the equivalence-versus-entailment boundary; H3, accuracy and consistency trade off in models trained on single ordered instances.

Measured on track 1 dev (runs of 2026-09-29): H1 supported (cue-only logistic regression SoftCons 0.79 at weighted F1 0.53); H2 supported (DeBERTa-v3-base 0.807 / 0.877 / 0.810 over three seeds, equivalence F1 0.45 to 0.78, direction confusions rare for both); H3 held inside the ML family and failed for the encoder, which gained both. Assignment 2 therefore targets decoder LLMs, where the pilot found the consistency gap, with pair-swap augmentation, a consistency loss over the pair and its reverse, and symmetric prompting as candidates.

## 2026-11-14: Assignment 2 method is reversal-equivariant LoRA on a small decoder

Decided from the Assignment 1 runs; the full plan and the fixed-decisions table are GitHub issue 13.

- **Method.** Frozen `Qwen/Qwen2.5-1.5B-Instruct` (`Qwen/Qwen2.5-0.5B-Instruct` for CPU checks), LoRA rank 16, alpha 32, dropout 0.05 on `q_proj`, `k_proj`, `v_proj`, `o_proj`. A fixed chat prompt asks for one option letter; the prediction is a softmax over the next-token logits of A, B, C, D. Loss: cross-entropy on both orders plus lambda times the Jensen-Shannon divergence between `p(. | a, b)` and the permuted `p(. | b, a)`. Prediction: symmetrized decoding, the average of the two orders. Code: `src/dico_nli/method/`.
- **Why.** DeBERTa still breaks the reversal rule on 32 to 37 of 277 dev pairs per seed, the pilot found decoders the least coherent family, and train already holds both orders of every reversible pair, so pair-swap alone adds information only for the 478 negatives.
- **Evidence rule.** Symmetrized decoding raises SoftCons by design, so it is judged on weighted F1 and HardCons, and single-pass decoding is always reported next to it. Corrected 2026-11-14: the plan (issue 13) claimed SoftCons 1.0 by construction, and the first trained run scored 0.906 and 0.986. The official scorer counts a NEGATIVE_OTHER prediction on a reversible pair as incompatible, so the official SoftCons of symmetrized predictions is one minus the share of reversible pairs answered NEGATIVE_OTHER. Pinned in `tests/regression/test_known_bugs.py`.
- **Assumption.** `Rev(NEGATIVE_OTHER) = NEGATIVE_OTHER` is ours; the organizers define no reverse for that label. Train has three negatives whose reversed text also occurs (two NEGATIVE_OTHER, one BACKWARD_ENTAILMENT that belongs to the conflicting `South Africans` / `South Africa` duplicate), dev has none.
- **Fixed settings.** Seeds 13, 42, 1234; AdamW, learning rate 2e-4, 3 epochs, 16 pairs per step, 6 % warm-up, weight decay 0.01; prompt limit 160 tokens, never truncated (longest prompt 132); epoch chosen by weighted F1 on the 20 % grouped slice of train; lambda 0 and 1 for the preliminary run, grid 0.25, 0.5, 1, 2 on validation in Assignment 3.
- **Compute, measured 2026-11-14 and fixed for every later run.** One NVIDIA L4 per job on Modal, bfloat16 activations with float32 weights, micro-batches of 8 pairs (both levers leave the optimisation step unchanged). Peak memory 16.1 GB, so a 16 GB T4 does not fit. About 135 s per epoch, 404 to 411 s for three epochs.
- **Preliminary run, seed 13, pipeline check only** (`experiments/2026-11-14-decoder-preliminary-track1/`, weighted F1 / SoftCons / HardCons on dev): 1.5B zero-shot 0.267 / 0.144 / 0.087; LoRA lambda 0 single pass 0.823 / 0.801 / 0.776, symmetrized 0.836 / 0.906 / 0.859; LoRA lambda 1 single pass 0.792 / 0.845 / 0.823, symmetrized 0.809 / 0.986 / 0.910. Lambda 1 kept epoch 1 and answers NEGATIVE_OTHER 55 times against 106 in gold; the lambda comparison is confounded until three seeds exist.
- **Dependency.** `peft` 0.21.3 (brings `accelerate` 1.15.0), approved 2026-11-14.
- **First recorded result.** Zero-shot, the 0.5B model answers EQUIVALENCE for 644 of 660 dev instances: weighted F1 0.112, SoftCons 0.957, HardCons 0.310 (`experiments/2026-11-14-decoder-preliminary-track1/`). A decoder without training reproduces the always-EQUIVALENCE baseline.

## 2026-12-04: Assignment 3 final runs, lambda 2, and what they showed

- **Runs.** 32 Modal jobs in two waves on 26 November 2026, one L4 each, one `source_sha256` for both (`experiments/2026-11-25-decoder-final-track1/`). Seeds 13, 42, 1234. Seed 13 at lambda 0 and 1 reproduces the preliminary run exactly.
- **Lambda 2**, chosen by highest mean validation weighted F1 over the grid {0.25, 0.5, 1, 2}, committed before any dev file was fetched. It is the grid's upper edge and weakly determined (validation means within 0.008).
- **Results under the pre-registered rule** (`experiments/2026-11-30-results-track1/`): H4 and H5 supported; H6 contradicted (the consistency loss is not shown to raise single-pass SoftCons); H7 not supported (symmetrized decoding raises HardCons, +0.071 ± 0.012, weighted F1 not shown). Proposed system 0.839 / 0.913 / 0.870 against DeBERTa 0.807 / 0.877 / 0.810; the lead is not shown (one seed's interval includes zero).
- **Not run, by decision:** class weighting (D10), Spanish and Basque (D6). **Late:** the error-category word lists were written after the final predictions (D11).
- **Reason for the framing.** The paper's headline is the decoding step, not the loss, because that is what the runs separate.

## Open, to decide with Assignment 1
- The ML baseline's feature set and the DL baseline's exact config (model, seed policy, epochs), with three seeds if compute allows.
- Which decoder LLM(s) for the method: open-weight, small enough for an A10 or A100 LoRA run.
- Whether to add Spanish or Basque after English, and when.
- Dependencies to add (`modal`, `transformers`, `datasets`, `scikit-learn`, plotting): each a team decision under the dependency rule.
- Which Assignment 1 to 3 items the topic makes inapplicable, and the justification to record in each deliverable README.
