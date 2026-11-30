"""DiCo-NLI demo: one phrase pair in both orders, from a saved adapter or from committed predictions.

    uv run python scripts/demo/dico_demo.py live --adapter <folder> "a red sports car" "a car"
    uv run python scripts/demo/dico_demo.py replay <instance_id> [<instance_id> ...]

Live mode loads the saved LoRA adapter (lambda 2, seed 13) on the public Qwen2.5-1.5B-Instruct
backbone, on CPU. Replay mode loads no model. Every computation that a reported number depends on
is in ``dico_nli``; this script only formats it.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd

from dico_nli.data import LABELS, REPO_ROOT, REVERSIBLE_LABELS, Instance, load_reference, reverse_label
from dico_nli.method.reversal import permute, reverse_with_negative, symmetrize

RUN = REPO_ROOT / "experiments" / "2026-11-25-decoder-final-track1"
SYSTEM = "qwen2.5-1.5b-lora-lambda2-seed13"


def scorer_counts_consistent(first: str, second: str) -> bool:
    """The official rule on a reversible pair: a NEGATIVE_OTHER answer never counts as consistent."""
    return first in REVERSIBLE_LABELS and second == reverse_label(first)


def top(row) -> str:
    return LABELS[int(row.argmax())]


def show(forward, reverse, reversible: bool | None) -> None:
    """``forward`` and ``reverse`` are the probabilities of (1, 2) and (2, 1) in LABELS order."""
    print(f"\n  {'label':22}{'order 1,2':>10}{'order 2,1':>11}{'symmetrized':>13}")
    average = symmetrize(forward, reverse)
    for k, label in enumerate(LABELS):
        print(f"  {label:22}{forward[k]:10.3f}{reverse[k]:11.3f}{average[k]:13.3f}")
    single = top(forward), top(reverse)
    both = top(average), top(permute(average))
    for name, pair in (("single pass", single), ("symmetrized", both)):
        obeys = pair[1] == reverse_with_negative(pair[0])
        verdict = "consistent" if scorer_counts_consistent(*pair) else "inconsistent"
        print(f"  {name:12} (1,2) {pair[0]}; (2,1) {pair[1]}")
        if reversible is None:
            print(f"    official scorer, if this is a reversible pair: {verdict}", end="")
        elif reversible:
            print(f"    official scorer: {verdict}", end="")
        else:
            print("    official scorer: not scored for consistency (gold is NEGATIVE_OTHER)", end="")
        print("" if verdict == "consistent" or not obeys else " (NEGATIVE_OTHER in both orders)")


def live(arguments) -> None:
    started = time.perf_counter()
    from dico_nli.method.decoder import DecoderClassifier, render_prompt

    print(f"LIVE MODE. Running a saved checkpoint: {arguments.adapter} on CPU.")
    classifier = DecoderClassifier.load(arguments.adapter, device="cpu")
    instance = Instance("demo", "demo", arguments.phrase1, arguments.phrase2, None)
    print("\nPrompt for order 1,2:\n" + render_prompt(classifier.tokenizer, instance.text1, instance.text2,
                                                       classifier.config.answer_format))
    forward, reverse = classifier.predict_both_orders([instance])
    show(forward[list(LABELS)].to_numpy()[0], reverse[list(LABELS)].to_numpy()[0], reversible=None)
    print(f"\n  Time from start to answer, imports and model load included: {time.perf_counter() - started:.1f} s")


def replay(arguments) -> None:
    print(f"REPLAY MODE. Committed development predictions of {SYSTEM}; no model is loaded.")
    forward, reverse = (pd.read_csv(RUN / "probabilities" / f"{SYSTEM}__{order}.csv").set_index("instance_id")
                        for order in ("forward", "reverse"))
    by_id = {instance.instance_id: instance for instance in load_reference(1, "dev")}
    for instance_id in arguments.instance_ids:
        if instance_id not in by_id:
            raise SystemExit(f"unknown development instance: {instance_id}")
        instance = by_id[instance_id]
        print(f"\n{instance_id}\n  phrase 1: {instance.text1}\n  phrase 2: {instance.text2}\n  gold (1,2): {instance.label}")
        show(forward.loc[instance_id, list(LABELS)].to_numpy(dtype=float),
             reverse.loc[instance_id, list(LABELS)].to_numpy(dtype=float), instance.reverse_pair_id is not None)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    modes = parser.add_subparsers(dest="mode", required=True)
    p = modes.add_parser("live", help="score two phrases with the saved adapter")
    p.add_argument("--adapter", type=Path, required=True)
    p.add_argument("phrase1")
    p.add_argument("phrase2")
    p.set_defaults(run=live)
    p = modes.add_parser("replay", help="show committed predictions for instance ids")
    p.add_argument("instance_ids", nargs="+")
    p.set_defaults(run=replay)
    arguments = parser.parse_args()
    arguments.run(arguments)


if __name__ == "__main__":
    main()
