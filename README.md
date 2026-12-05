<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 640px)" srcset="assets/readme/hero-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="assets/readme/hero-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
  <img alt="DiCo-NLI, SemEval-2027 Task 2: a phrase pair swaps order and its label flips from forward to backward entailment, consistent when reversed" src="assets/readme/hero-light.svg" width="1200">
</picture>

A computer is given two short phrases and has to say how they relate: they mean the same thing, the first says more than the second, the second says more than the first, or neither. Then the same two phrases come back in the opposite order, and the answer has to flip to match. The task scores two things: how many answers are right, and whether the two orders agree.

[Task page](https://inigolopezgazpio.net/SemEval-2027-Task-2-DiCo-NLI/) · [Data and official scorer](https://github.com/ilopezgazpio/SemEval-2027-Task-2-DiCo-NLI) · The task has English, Spanish, Basque and mixed tracks. This project covers English.

## The four relations

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/relations-dark.svg">
  <img alt="EQUIVALENCE: each phrase entails the other. FORWARD_ENTAILMENT: the first entails the second. BACKWARD_ENTAILMENT: the second entails the first. NEGATIVE_OTHER: neither direction holds." src="assets/readme/relations-light.svg" width="1200">
</picture>

## What we found

We trained a small, freely available AI language model (Qwen2.5-1.5B) to do the task, and compared it with a standard model built for this kind of task (DeBERTa-v3).

- **Training is what makes it work.** Untrained, the small model scores 27 out of 100 on the main score. Trained, it scores 84, level with the standard model's 81. The gap between those two is too small to call a winner.
- **Reading each pair both ways helps.** When the model reads the two phrases in both orders and averages its two answers, the pairs it gets right in both orders rise from 80 to 87 in every 100. This needs no extra training.
- **Our extra training rule did not clearly help.** We also trained the model with a rule that pushes its two answers to agree. Across three repeat runs, we could not tell it apart from training without the rule.
- **Most mistakes are about whether the phrases are related at all.** The model rarely mixes up which phrase says more (about 1 pair in 100). More often, it finds a link where there is none: in a third of the unrelated pairs.

| Model | Main score (weighted F1) | Pairs right in both orders (HardCons) |
|---|---:|---:|
| Standard model, DeBERTa-v3 | 0.807 | 0.810 |
| Small model, untrained | 0.267 | 0.087 |
| Small model, trained, one reading | 0.823 | 0.799 |
| Small model, trained, both readings averaged | 0.839 | 0.870 |

Scores are on the task's development set, averaged over three runs; the official test set comes out on 10 January 2027. The [paper](docs/deliverables/assignment-3-experiments-and-paper/SemEval_Task2_DiCo_NLI_Group_9_Assignment_3.pdf) gives every result with its uncertainty, and the [slides](docs/deliverables/assignment-3-experiments-and-paper/slides/same-words-flipped-order.pdf) give the short version.

## The three assignments

All three are submitted.

1. Problem, literature and baseline (October 2026).
2. Approach and experimental design (November 2026).
3. Experiments, analysis and research paper (December 2026): the [paper](docs/deliverables/assignment-3-experiments-and-paper/SemEval_Task2_DiCo_NLI_Group_9_Assignment_3.pdf) and the [slides](docs/deliverables/assignment-3-experiments-and-paper/slides/same-words-flipped-order.pdf).

## Run it yourself

```
git clone https://github.com/Fawwad795/dico-nli-semeval2027-group-9.git
cd dico-nli-semeval2027-group-9
uv sync
uv run pytest
```

Requires [uv](https://docs.astral.sh/uv/), which also installs Python 3.11 if needed. How to download the data and repeat every result is in the [reproducibility guide](docs/deliverables/assignment-3-experiments-and-paper/reproducibility/README.md).

## What is where

| Folder | Holds |
|---|---|
| [src/dico_nli/](src/dico_nli/) | The project's code: loading the data, the models, scoring |
| [tests/](tests/) | Automated checks for that code |
| [experiments/](experiments/) | One folder per experiment, with its settings and results |
| [datasets/](datasets/) | Where the data comes from and how to download it; the data itself is not stored here |
| [notebooks/](notebooks/) | Step-by-step notebooks that recreate each experiment's results |
| [docs/deliverables/](docs/deliverables/) | What was handed in for the assignments |
| [docs/research/](docs/research/) | Our notes on the research papers we read |
| [docs/paper/](docs/paper/) | The source files and figures of the paper |

## Team

Muhammad Shaheer Saleh · Ahmad Imran · Syed Fawwad Ahmed · Aqib Raza

Large Language Models course, semester 7, NUST.

---

<p align="center">
  <a href=".python-version">
    <img src="https://img.shields.io/badge/python-3.11-3776AB?logo=python&logoColor=white" alt="Python 3.11">
  </a>
  <a href="https://docs.astral.sh/uv/">
    <img src="https://img.shields.io/badge/env-uv-261230?logo=uv&logoColor=white" alt="uv">
  </a>
  <a href="tests/">
    <img src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white" alt="pytest">
  </a>
  <a href="https://inigolopezgazpio.net/SemEval-2027-Task-2-DiCo-NLI/">
    <img src="https://img.shields.io/badge/SemEval--2027-Task%202-8250df" alt="SemEval-2027 Task 2">
  </a>
</p>
