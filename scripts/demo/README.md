# Demo

`dico_demo.py` shows one phrase pair in both orders: the four label probabilities, the single-pass and symmetrized answers, and whether the official scorer would count the pair as consistent. A NEGATIVE_OTHER answer on a reversible pair counts as inconsistent. No token, key or private data is used.

## Replay mode (no model)

```
uv run python scripts/demo/dico_demo.py replay dico_phrasis_0000002__en-en__original
```

Reads the committed development probabilities of `qwen2.5-1.5b-lora-lambda2-seed13` in `experiments/2026-11-25-decoder-final-track1/probabilities/` and the gold labels from `datasets/dico-nli/`. On all 660 development instances its answers equal the committed prediction files, in both decodings (checked 30 November 2026). The ids for the presentation come from Ahmad's `tables/demo_cases.csv` (seeded draws, not hand-picked), which is not merged yet.

## Live mode (saved adapter, CPU)

```
uv run python scripts/demo/dico_demo.py live --adapter <unzipped adapter folder> "a red sports car" "a car"
```

Unzip `qwen2.5-1.5b-lora-lambda2-seed13-final.zip` (from Fawwad; not in git). The first run downloads Qwen2.5-1.5B-Instruct. Live mode also prints the prompt, states that it runs a saved checkpoint, and prints the time to the answer.

Status: exercised end to end only with a tiny randomly initialised local model. **Not yet run on the final adapter.** Its checksums match `HANDOFF.md` and its dev probabilities equal the committed files. Cold-start time on a laptop: not measured yet.
