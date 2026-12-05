# Demo

`dico_demo.py` shows one phrase pair in both orders: the four label probabilities, the single-pass and symmetrized answers, and whether the official scorer would count the pair as consistent. A NEGATIVE_OTHER answer on a reversible pair counts as inconsistent. No token, key or private data is used.

## Replay mode (no model)

```
uv run python scripts/demo/dico_demo.py replay dico_phrasis_0000002__en-en__original
```

Reads the committed development probabilities of `qwen2.5-1.5b-lora-lambda2-seed13` in `experiments/2026-11-25-decoder-final-track1/probabilities/` and the gold labels from `datasets/dico-nli/`. On all 660 development instances its answers equal the committed prediction files, in both decodings (checked 30 November 2026). The ids for the presentation come from Ahmad's `tables/demo_cases.csv` (seeded draws, not hand-picked) in `experiments/2026-12-03-error-analysis-final-track1/`.

## Live mode (saved adapter, CPU)

```
uv run python scripts/demo/dico_demo.py live --adapter <unzipped adapter folder> "a red sports car" "a car"
```

Unzip `qwen2.5-1.5b-lora-lambda2-seed13-final.zip` (from Fawwad; not in git). The first run downloads Qwen2.5-1.5B-Instruct. Live mode also prints the prompt, states that it runs a saved checkpoint, and prints the time to the answer.

Status: run on the final adapter on 4 December 2026, on a Windows 11 laptop CPU, for the four seeded cases of `demo_cases.csv`. With the backbone cached, one run takes 52 to 59 s from start to answer, model load included; the first run, which downloads the backbone, took 651.5 s. Every answer equals replay mode's, and the probabilities agree with the committed GPU probabilities to within 0.004. The transcripts and their rendered images are in `docs/deliverables/assignment-3-experiments-and-paper/demo/`.
