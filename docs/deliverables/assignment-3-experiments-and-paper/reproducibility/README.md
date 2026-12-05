# Reproducibility package: Assignment 3

How to rebuild every reported number of the Assignment 3 paper from a fresh copy of this repository. The package is the zip of the tracked files of one commit (see [Building the zip](#building-the-zip)). It holds the code, `pyproject.toml` and `uv.lock`, the Modal image pins, every promoted prediction, probability, run record, wave log and results table, and the paper source. It does not hold the task data or the trained adapters; both are explained below.

## What needs what

| Step | Needs |
|---|---|
| 1 to 4, 7 to 9 | Python 3.11 and [uv](https://docs.astral.sh/uv/); git; a LaTeX distribution with `latexmk` for step 9. No GPU, no account, no key |
| 5 and 6 (the GPU runs) | A [Modal](https://modal.com) account with its token configured (`uv run modal token new`) and about 4 US dollars of credit. One NVIDIA L4 per job |

Everything after step 6 reads committed files only, so steps 7 to 9 reproduce every table and figure without a GPU.

## Execution order from a fresh clone

Run every command from the repository root. On Windows use Git Bash. The `PYTHONIOENCODING=utf-8` prefix keeps the scorer and notebook output readable on Windows consoles. On Windows, also run `export PYTHONUTF8=1` once in the shell before the notebooks: without it, `jupyter execute` reads the notebooks in the console's code page and writes the ± sign of the tables as `Â±`, so the regenerated tables no longer match the committed ones byte for byte. macOS and Linux need nothing extra.

### 1. Install the environment

```
uv sync
```

Expected: uv creates `.venv/` with Python 3.11 and the locked packages (torch 2.14.0, transformers 5.17.0, peft 0.21.3 among them). The development tools (pytest, jupyter, Modal) are in the default `dev` group and come with it.

### 2. Download the task data and the official scorer

The data are distributed by the organizers under GPL-3.0 and are not copied here. The command, the commit and the checksum of every file we read are recorded in `datasets/dico-nli.json`:

```
git clone https://github.com/ilopezgazpio/SemEval-2027-Task-2-DiCo-NLI.git datasets/dico-nli
git -C datasets/dico-nli checkout 588968e610197ddc4c440314701cbc587afc4c1b
```

Expected: `datasets/dico-nli/final_data/train/` and `dev/` exist, with 3,042 and 660 rows in the track 1 reference files, and `datasets/dico-nli/evaluation_functions/` holds the official scorer.

### 3. Run the tests

```
uv run pytest
```

Expected: every test passes (195 on the commit this README was written for). The tests use a committed 12-instance fixture and, where they need it, the clone from step 2; they download nothing and load no real model.

### 4. Splits

Nothing to run. Every model that needs held-out data takes it from train with `dico_nli.data.grouped_split(train, 0.2, seed)`: 20 % of the source pairs, drawn with the run's seed, so both orders of a pair stay on one side. Seeds 13, 42 and 1234 give 599, 615 and 603 validation instances (`experiments/2026-11-25-decoder-final-track1/tables/run_costs.csv`).

### 5. GPU runs, wave A (needs Modal)

```
PYTHONIOENCODING=utf-8 uv run modal run --detach scripts/modal/train_decoder.py::main --run-id 2026-11-25-decoder-final-wave-a --jobs experiments/2026-11-25-decoder-final-track1/wave_a_jobs.json
```

Then fetch the validation part only, and choose lambda before any development file is fetched:

```
PYTHONIOENCODING=utf-8 uv run python scripts/modal/fetch_wave.py --run-id 2026-11-25-decoder-final-wave-a --jobs experiments/2026-11-25-decoder-final-track1/wave_a_jobs.json --part validation --dest artifacts/decoder-final-track1
PYTHONIOENCODING=utf-8 uv run jupyter execute notebooks/assignment-3/01_lambda_selection.ipynb
```

Expected: 16 jobs (zero-shot and LoRA at lambda 0, 0.25, 0.5, 1 and 2, seeds 13, 42 and 1234), 410 to 509 s of training per 1.5B job, about $2 billed. Both fetches of the recorded runs returned 64 of 64 expected files (`findings.md` of the run folder). The notebook writes `lambda_selection.json` with `chosen_lambda: 2.0`. Commit and push it before the next fetch, so the order is on record.

### 6. GPU runs, wave B (needs Modal), and the development fetch

```
PYTHONIOENCODING=utf-8 uv run modal run --detach scripts/modal/train_decoder.py::main --run-id 2026-11-26-decoder-final-wave-b --jobs experiments/2026-11-25-decoder-final-track1/wave_b_jobs.json
PYTHONIOENCODING=utf-8 uv run python scripts/modal/fetch_wave.py --run-id 2026-11-26-decoder-final-wave-b --jobs experiments/2026-11-25-decoder-final-track1/wave_b_jobs.json --part validation --dest artifacts/decoder-final-track1
PYTHONIOENCODING=utf-8 uv run python scripts/modal/fetch_wave.py --run-id 2026-11-25-decoder-final-wave-a --jobs experiments/2026-11-25-decoder-final-track1/wave_a_jobs.json --part dev --dest artifacts/decoder-final-track1
PYTHONIOENCODING=utf-8 uv run python scripts/modal/fetch_wave.py --run-id 2026-11-26-decoder-final-wave-b --jobs experiments/2026-11-25-decoder-final-track1/wave_b_jobs.json --part dev --dest artifacts/decoder-final-track1
PYTHONIOENCODING=utf-8 uv run jupyter execute notebooks/assignment-3/02_final_runs_track1.ipynb
```

Expected: 16 more jobs (without reversed negatives at lambda 0 and 2, label words at zero-shot and lambda 2, Qwen2.5-0.5B at lambda 0 and 2), about $1.86 billed. Notebook 02 promotes the predictions, probabilities, run records, logs and tables into `experiments/2026-11-25-decoder-final-track1/` and checks that the predictions recomputed from the saved probabilities equal the files written in the container. The development probabilities in both orders should equal the committed ones; on the L4 the repeat of seed 13 at lambda 0 and 1 matched an earlier run exactly (`tables/repeat_check.csv`). On another GPU type, expect small differences.

The DeBERTa-v3-base baseline of Assignment 1 is reused unchanged from `experiments/2026-09-29-deberta-base-track1/` (saved probabilities, three seeds). It was trained on a T4 with `scripts/modal/train_encoder.py`; rerunning it is not needed for Assignment 3.

### 7. Results, ablations and figures (no GPU)

```
PYTHONIOENCODING=utf-8 uv run jupyter execute notebooks/assignment-3/03_results_and_ablations.ipynb
```

Expected: about 20 to 30 s. The notebook asserts that the 84 prediction sets it reads agree with the official scorer on weighted F1, SoftCons and HardCons, then rewrites `experiments/2026-11-30-results-track1/`: `tables/main_results.csv`, `secondary.csv`, `hypotheses.csv`, `ablations.csv`, `subgroups.csv`, one `confusion_<system>__<decoding>.csv` per system, five figures in `figures/`, the twin-only symmetrized predictions with their official scores, and `config.json` (82 verdicts, 10,000 bootstrap resamples, seed 13). The tables must be identical to the committed ones; `git diff --stat experiments/2026-11-30-results-track1/tables` should show no change. `findings.md` is written by hand and is not regenerated.

### 8. Error analysis

```
PYTHONIOENCODING=utf-8 uv run jupyter execute notebooks/assignment-3/04_error_analysis.ipynb
```

Expected: the notebook reads the final predictions of step 5 and the DeBERTa predictions, and rewrites the tables of `experiments/2026-12-03-error-analysis-final-track1/`: `error_table.csv` (one row per development instance), `category_rates.csv` and its per-seed copy, `changed_errors.csv`, `negative_counts.csv`, `stable_errors.csv`, the seeded `examples.csv` and `demo_cases.csv`, and the figure `figures/f5_error_rates.pdf`. The tables must match the committed ones, except that a few standard deviations in `category_rates.csv` can be written with a different 17th significant digit; read back as numbers they are equal to the committed ones (seen in the package test below). Three things to know:

- The notebook leaves every judge file that already holds judgments (`tables/ambiguity_sample_*.csv`) as it is, and checks that its fresh seeded draw selects the same 40 instances, so the ratings of the ambiguity sample are never regenerated. The agreement between the two judges is computed by `dico_nli.errors.agreement_from_files`; the folder's own `README.md` gives the call.
- The notebook also keeps the committed `config.json`, the record of the original run, and only checks its data commit and seeds. It prints whether the hash of `src/dico_nli/errors.py` still matches the recorded one; it does not, because the agreement function gained a parameter after the run, without changing any category rule.
- The error-category word lists were written after the final predictions existed (deviation D11 in the paper's appendix), so this step reproduces the analysis and is not evidence that the categories were fixed in advance.

### 9. The paper

```
cd docs/paper
latexmk -pdf main
```

Expected: `main.pdf` with no undefined references. Every figure in `docs/paper/figures/` is a copy of a PDF under `experiments/` (the results figures come from `experiments/2026-11-30-results-track1/figures/`).

## Trained adapters

The LoRA adapters are about 17 MB each and are not in git. The three adapters of the proposed system (lambda 2, seeds 13, 42 and 1234) are kept by Fawwad; whether they go up as GitHub release assets was on the team's agenda for 30 November 2026. Until a release exists, retrain them with step 5: the runs are deterministic on the L4 for a given seed, as the repeat check shows. The backbone, Qwen2.5-1.5B-Instruct, is downloaded from Hugging Face under its Apache 2.0 licence and needs no token. The task data stay with the organizers under GPL-3.0 (step 2).

## Building the zip

The submitted zip holds the repository's files, minus:

- the files that configure the team's coding assistant: `.claude/`, `CLAUDE.md`, `.mcp.json`, and the browser helpers in `scripts/lib/`;
- the team's working documents: `CONTRIBUTING.md`, `docs/governance/`, the folder README of this assignment's deliverables, and the slide planning notes (`slides/brief.md`, `slides/storyboard.md`, `slides/art-direction.md`);
- the Assignment 1 and 2 deliverables, which were graded separately, and the course's Assignment 3 brief;
- `scripts/readme/build_assets.py`, which only redraws the images of the repository README, and `.gitignore`.

Nothing that a step above reads is left out. Nothing ignored (`.venv/`, `artifacts/`, `datasets/dico-nli/`, build output) can enter the zip, because the list of files comes from git. From a clean checkout of the submitted commit:

```
git archive --format=zip --prefix=dico-nli-group-9/ -o dico-nli-group-9-assignment-3.zip HEAD -- . ':!.claude' ':!CLAUDE.md' ':!.mcp.json' ':!CONTRIBUTING.md' ':!docs/governance' ':!.gitignore' ':!scripts/lib' ':!scripts/readme/build_assets.py' ':!docs/deliverables/assignment-1-problem-and-baseline' ':!docs/deliverables/assignment-2-approach-and-design' ':!docs/deliverables/assignment-3-experiments-and-paper/README.md' ':!docs/deliverables/assignment-3-experiments-and-paper/Assignment_3_Experiments_Analysis_and_Research_Paper.pdf' ':!docs/deliverables/assignment-3-experiments-and-paper/slides/brief.md' ':!docs/deliverables/assignment-3-experiments-and-paper/slides/storyboard.md' ':!docs/deliverables/assignment-3-experiments-and-paper/slides/art-direction.md'
```

## Test of the package from an empty folder

### Submitted package, 5 December 2026

Run on Windows 11, Git Bash, uv 0.11.7, with `PYTHONUTF8=1`, on the zip built from the working tree of the branch `assignment-3/final-assembly` with the exclusions above (824 files, 12.0 MB), unzipped into a new empty folder outside the repository:

- `uv sync` completed. The data files copied from the organizers' clone matched all 6 checksums recorded in `datasets/dico-nli.json`.
- `uv run pytest`: 218 passed, 1 skipped (the test that needs a git checkout, as below).
- Notebook 03 ran without error; the regenerated `tables/` folder of `experiments/2026-11-30-results-track1/` is byte-identical to the one in the zip. Its figures and `config.json` are rewritten with new bytes, as expected.
- Notebook 04 ran without error and left `config.json` unchanged. Of its tables, only `category_rates.csv` differs, in the last digit of some standard deviations as written; read back as numbers, all 189 rows are equal to the committed ones.
- `latexmk` built the 18-page paper with no undefined reference or citation.

### First package test, 30 November 2026

Run on 30 November 2026, macOS 26 (Apple silicon), uv 0.9, on the zip of the branch `assignment-3/results-and-ablations` at the commit that added this README:

1. `git archive` as above, then `unzip` into a new empty folder outside the repository.
2. In that folder: `uv sync`, then the two `git` commands of step 2.
3. `uv run pytest`: see the result recorded below.
4. `PYTHONIOENCODING=utf-8 uv run jupyter execute notebooks/assignment-3/03_results_and_ablations.ipynb`, then a byte comparison of the regenerated `tables/` with the copy in the zip.

Result:

- The zip was 7.4 MB. `uv sync` and the data clone completed without error.
- `uv run pytest`: 194 passed, 1 skipped. The skipped test (`tests/unit/test_experiments.py`) needs a git checkout to read a commit, which an extracted zip is not.
- Notebook 03 ran in 19.9 s. The regenerated `tables/` folder is byte-identical to the one in the zip (`diff -r` reports nothing). Its `config.json` records `repo_commit: unknown`, as expected outside a git checkout.
- Steps 5 and 6 were not rerun: they need a Modal account and are recorded by their run logs instead. Notebooks 01 and 02 read the fetched waves under `artifacts/`, which only exist after those steps.
