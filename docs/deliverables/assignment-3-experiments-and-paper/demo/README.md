# Demo fallback

The record of the demo, for the case where it cannot run live in the presentation. The demo script and its guide are in `scripts/demo/`.

## What the demo shows

One phrase pair, read in both orders by the proposed system (Qwen2.5-1.5B-Instruct with the LoRA adapter of lambda 2, seed 13): the prompt, the four label probabilities for each order, the single-pass and symmetrized answers, and whether the official scorer would count the pair as consistent. It runs a saved checkpoint on CPU. It uses no token, key or private data.

## The four cases

The cases are the seeded draws in `experiments/2026-12-03-error-analysis-final-track1/tables/demo_cases.csv` (seed 13, one per group, not hand-picked).

| Case | Phrase 1 | Phrase 2 | Gold | What it shows |
|---|---|---|---|---|
| 1 | on the brown horse | a horse | FORWARD_ENTAILMENT | Right in both orders, single pass and symmetrized |
| 2 | A red and white double decker bus is parked | Parked white double decker bus | FORWARD_ENTAILMENT | A success of the decoding step: the single pass answers NEGATIVE_OTHER for the reversed order, so the pair is inconsistent; averaging the two orders makes both answers right |
| 3 | Nigeria lawmaker | Nigerian MP | NEGATIVE_OTHER | A failure: the model answers EQUIVALENCE with probability 0.999. The proposed system gets this instance wrong with all three seeds |
| 4 | is lying | laying | EQUIVALENCE | A failure the decoding step does not fix: after averaging, both orders answer NEGATIVE_OTHER, which the official scorer counts as inconsistent on a reversible pair |

## Files

- `live-1-correct-both-orders.txt` to `live-4-negative-on-reversible.txt`: the full terminal output of the four live runs, made on 4 December 2026 on a Windows 11 laptop CPU with the final adapter. Run 1 includes the first download of the backbone.
- `live-1.png` to `live-4.png`: each transcript rendered as an image, with the library warnings and the progress bar removed. They are text renderings of the saved output, not captures of the screen.
- `replay-transcript.txt`: replay mode on the same four instances, which reads the committed development probabilities and loads no model.

## Timing

| Run | Time from start to answer |
|---|---|
| 1, first run, backbone not yet downloaded (about 3 GB) | 651.5 s |
| 2, backbone cached | 59.0 s |
| 3, backbone cached | 52.3 s |
| 4, backbone cached | 58.0 s |

Each run starts a new process, so the 52 to 59 seconds are a cold start: imports, loading the model from disk and scoring both orders. Download the backbone before the presentation.

## Live against replay

The live probabilities agree with the committed GPU probabilities to within 0.004 on these four cases, and every answer is the same (compare the `live-*.txt` files with `replay-transcript.txt`). The small differences are expected: the committed files come from an NVIDIA L4 with bfloat16 activations, and the live runs use float32 on a CPU.

No screen recording was made.
