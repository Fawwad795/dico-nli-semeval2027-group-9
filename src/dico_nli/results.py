"""Results computations for Assignment 3: seed summaries, matched-seed comparisons under the
decision rule of issue #25, multi-system bootstrap contrasts, and the secondary measures.

The paired bootstrap here resamples source pairs exactly as ``stats.bootstrap_difference`` does
(same generator, same draws, same percentile interval), so with weights ``(1, -1)`` it returns
the same numbers. It differs only in how a resample is scored: every metric is a function of
per-pair counts, so a resample is a vector of pair multiplicities and all resamples are scored
at once as matrix products. That makes one call take well under a second instead of half a
minute, which is what lets the results notebook keep 10,000 resamples for every table.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .data import LABELS, REVERSIBLE_LABELS, Instance, group_pairs, reverse_label
from .method.reversal import symmetrize
from .stats import _check_labels, mcnemar_exact

MARGIN = 0.02
BASE_METRICS = ("weighted_f1", "macro_f1", "soft_cons", "hard_cons", "accuracy")
LABEL_F1_METRICS = tuple(f"f1_{label}" for label in LABELS)
METRIC_NAMES = BASE_METRICS + LABEL_F1_METRICS


# --- seed summaries ---------------------------------------------------------------------------


def seed_summary(rows: Sequence[Mapping[str, float]], seed_key: str = "seed") -> dict[str, dict]:
    """Mean, sample standard deviation (``ddof=1``) and per-seed values of every metric.

    Each row is one seed's scores. A single row has ``std`` None: one run has no spread.
    """
    seeds = [row[seed_key] for row in rows]
    if not rows:
        raise ValueError("no rows to summarise")
    if len(set(seeds)) != len(seeds):
        raise ValueError(f"duplicate seeds: {seeds}")
    metrics = [key for key in rows[0] if key != seed_key]
    summary = {}
    for metric in metrics:
        values = [float(row[metric]) for row in rows]
        summary[metric] = {
            "mean": statistics.fmean(values),
            "std": statistics.stdev(values) if len(values) > 1 else None,
            "per_seed": dict(zip(seeds, values)),
        }
    return summary


# --- metrics as functions of pair counts --------------------------------------------------------


def _gold_labels(instances: Sequence[Instance]) -> dict[str, str]:
    by_id = {instance.instance_id: instance.label for instance in instances}
    if len(by_id) != len(instances):
        raise ValueError("gold contains duplicate instance ids")
    if any(label is None for label in by_id.values()):
        raise ValueError("gold contains unlabeled instances")
    return by_id


class _PairCounts:
    """Per-source-pair counts of everything the metrics need, for one prediction set."""

    def __init__(self, pairs: Mapping[str, list[Instance]], pair_ids: Sequence[str],
                 gold: Mapping[str, str], predictions: Mapping[str, str]):
        n_pairs, n_labels = len(pair_ids), len(LABELS)
        self.size = np.zeros(n_pairs)
        self.correct = np.zeros(n_pairs)
        self.reversible = np.zeros(n_pairs)
        self.compatible = np.zeros(n_pairs)
        self.both_correct = np.zeros(n_pairs)
        self.tp = np.zeros((n_pairs, n_labels))
        self.fp = np.zeros((n_pairs, n_labels))
        self.fn = np.zeros((n_pairs, n_labels))
        for p, pair_id in enumerate(pair_ids):
            members = pairs[pair_id]
            self.size[p] = len(members)
            for instance in members:
                g, y = gold[instance.instance_id], predictions[instance.instance_id]
                self.correct[p] += g == y
                gi, yi = LABELS.index(g), LABELS.index(y)
                if gi == yi:
                    self.tp[p, gi] += 1
                else:
                    self.fp[p, yi] += 1
                    self.fn[p, gi] += 1
            if len(members) == 2:
                first, second = members
                y1, y2 = predictions[first.instance_id], predictions[second.instance_id]
                self.reversible[p] = 1
                self.compatible[p] = y1 in REVERSIBLE_LABELS and y2 == reverse_label(y1)
                self.both_correct[p] = (y1 == gold[first.instance_id]) and (y2 == gold[second.instance_id])

    def scores(self, counts: np.ndarray, metric: str) -> np.ndarray:
        """``metric`` for each row of ``counts`` (resamples by pairs of multiplicities)."""
        counts = np.atleast_2d(counts).astype(float)
        if metric in ("soft_cons", "hard_cons"):
            numerator = counts @ (self.compatible if metric == "soft_cons" else self.both_correct)
            denominator = counts @ self.reversible
            return np.divide(numerator, denominator, out=np.zeros_like(numerator), where=denominator > 0)
        if metric == "accuracy":
            return (counts @ self.correct) / (counts @ self.size)
        tp, fp, fn = counts @ self.tp, counts @ self.fp, counts @ self.fn
        denominator = 2 * tp + fp + fn
        f1 = np.divide(2 * tp, denominator, out=np.zeros_like(tp), where=denominator > 0)
        support = tp + fn
        if metric == "weighted_f1":
            return (support * f1).sum(axis=1) / support.sum(axis=1)
        if metric == "macro_f1":
            present = support > 0
            return (f1 * present).sum(axis=1) / present.sum(axis=1)
        return f1[:, LABELS.index(metric.removeprefix("f1_"))]


def _check_metric(metric: str) -> None:
    if metric not in METRIC_NAMES:
        raise ValueError(f"unknown metric {metric!r}; choose from {list(METRIC_NAMES)}")


def _prepare(instances: Sequence[Instance], predictions: Sequence[Mapping[str, str]]):
    instances = list(instances)
    gold = _gold_labels(instances)
    for system in predictions:
        _check_labels(gold, system)
    pairs = group_pairs(instances)
    if not pairs:
        raise ValueError("gold contains no source pairs")
    pair_ids = sorted(pairs)
    return pair_ids, [_PairCounts(pairs, pair_ids, gold, system) for system in predictions]


def metric_value(instances: Sequence[Instance], predictions: Mapping[str, str], metric: str) -> float:
    """One metric of one prediction set. Matches ``stats.METRICS`` and the official scorer;
    adds ``accuracy`` and per-label F1 as ``f1_<LABEL>``."""
    _check_metric(metric)
    pair_ids, (counts,) = _prepare(instances, [predictions])
    return float(counts.scores(np.ones(len(pair_ids)), metric)[0])


# --- bootstrap and matched comparisons ----------------------------------------------------------


def _resample_counts(n_pairs: int, n_resamples: int, seed: int) -> np.ndarray:
    """Pair multiplicities of each resample, drawn exactly as ``stats.bootstrap_difference``."""
    rng = np.random.default_rng(seed)
    counts = np.empty((n_resamples, n_pairs), dtype=np.int32)
    for k in range(n_resamples):
        counts[k] = np.bincount(rng.integers(0, n_pairs, size=n_pairs), minlength=n_pairs)
    return counts


def bootstrap_contrast(
    gold: Sequence[Instance],
    predictions: Sequence[Mapping[str, str]],
    weights: Sequence[float],
    metric: str,
    n_resamples: int = 10_000,
    seed: int = 13,
) -> tuple[float, float, float]:
    """The weighted sum of one metric over several prediction sets, with a 95% interval from
    one paired bootstrap that resamples the same source pairs for every set.

    Weights ``(1, -1)`` give ``stats.bootstrap_difference``; ``(1, -1, -1, 1)`` gives the
    interaction contrast ``(A1 - B1) - (A2 - B2)``.
    """
    _check_metric(metric)
    if len(weights) != len(predictions):
        raise ValueError(f"{len(weights)} weights for {len(predictions)} prediction sets")
    if n_resamples <= 0:
        raise ValueError("n_resamples must be positive")
    pair_ids, systems = _prepare(gold, predictions)
    ones = np.ones(len(pair_ids))
    observed = sum(w * system.scores(ones, metric)[0] for w, system in zip(weights, systems))
    counts = _resample_counts(len(pair_ids), n_resamples, seed)
    sampled = sum(w * system.scores(counts, metric) for w, system in zip(weights, systems))
    low, high = np.percentile(sampled, [2.5, 97.5])
    return float(observed), float(low), float(high)


@dataclass(frozen=True)
class SeedDifference:
    seed: int
    difference: float
    low: float
    high: float
    a_wrong_b_right: int
    a_right_b_wrong: int
    p_value: float


@dataclass(frozen=True)
class MatchedComparison:
    metric: str
    per_seed: tuple[SeedDifference, ...]
    mean: float
    std: float | None

    @property
    def intervals(self) -> list[tuple[float, float]]:
        return [(row.low, row.high) for row in self.per_seed]


def _is_prediction_set(value) -> bool:
    return isinstance(value, Mapping) and all(isinstance(label, str) for label in value.values())


def compare_matched(
    gold: Sequence[Instance],
    a_by_seed: Mapping[int, Mapping[str, str]],
    b_by_seed: Mapping[int, Mapping[str, str]] | Mapping[str, str],
    metrics: Sequence[str],
    n_resamples: int = 10_000,
    seed: int = 13,
) -> dict[str, MatchedComparison]:
    """A minus B per seed, for each metric: the difference d_s, its paired-bootstrap interval,
    the exact McNemar counts and p-value; then the mean and sample standard deviation of d_s.

    ``b_by_seed`` may be one fixed prediction set (a deterministic system such as zero-shot),
    which is then compared with every seed of A.
    """
    instances = list(gold)
    gold_labels = _gold_labels(instances)
    if _is_prediction_set(b_by_seed):
        b_by_seed = {s: b_by_seed for s in a_by_seed}
    if set(a_by_seed) != set(b_by_seed):
        raise ValueError(f"seeds differ: {sorted(a_by_seed)} against {sorted(b_by_seed)}")
    results = {}
    for metric in metrics:
        rows = []
        for s in a_by_seed:
            a, b = a_by_seed[s], b_by_seed[s]
            difference, low, high = bootstrap_contrast(instances, [a, b], (1, -1), metric, n_resamples, seed)
            wrong_right, right_wrong, p_value = mcnemar_exact(gold_labels, a, b)
            rows.append(SeedDifference(s, difference, low, high, wrong_right, right_wrong, p_value))
        differences = [row.difference for row in rows]
        results[metric] = MatchedComparison(
            metric,
            tuple(rows),
            statistics.fmean(differences),
            statistics.stdev(differences) if len(differences) > 1 else None,
        )
    return results


# --- the decision rule --------------------------------------------------------------------------


@dataclass(frozen=True)
class Verdict:
    direction: str
    non_inferior: bool
    equivalent: bool


def verdict(
    intervals: Sequence[tuple[float, float]], mean: float, std: float | None, margin: float = MARGIN
) -> Verdict:
    """The decision rule of issue #25 on the per-seed intervals of A minus B.

    Shown (A higher or lower): every interval excludes zero on the same side and the absolute
    mean exceeds the standard deviation of the per-seed differences; with one run (``std`` None)
    the single interval decides alone. Mixed: intervals exclude zero on opposite sides. Not
    shown: anything else. Non-inferior: every lower bound above ``-margin``. Equivalent: every
    interval inside ``(-margin, margin)``. All comparisons are strict.
    """
    if not intervals:
        raise ValueError("verdict needs at least one interval")
    above = [low > 0 for low, _ in intervals]
    below = [high < 0 for _, high in intervals]
    spread_ok = std is None or abs(mean) > std
    if all(above) and spread_ok:
        direction = "shown, A higher"
    elif all(below) and spread_ok:
        direction = "shown, A lower"
    elif any(above) and any(below):
        direction = "mixed"
    else:
        direction = "not shown"
    return Verdict(
        direction,
        non_inferior=all(low > -margin for low, _ in intervals),
        equivalent=all(low > -margin and high < margin for low, high in intervals),
    )


def select_lambda(means: Mapping[float, float]) -> float:
    """The lambda with the highest mean validation weighted F1, compared at full precision;
    only an exactly equal mean goes to the smaller lambda."""
    if not means:
        raise ValueError("no lambda to choose from")
    return min(means, key=lambda value: (-means[value], value))


# --- secondary measures -------------------------------------------------------------------------


def recovered_share(
    lora: Mapping[int, float], zero_shot: float, deberta: Mapping[int, float]
) -> dict[int, float]:
    """H5: r = (LoRA - zero-shot) / (DeBERTa - zero-shot), per seed."""
    if set(lora) != set(deberta):
        raise ValueError(f"seeds differ: {sorted(lora)} against {sorted(deberta)}")
    return {s: (lora[s] - zero_shot) / (deberta[s] - zero_shot) for s in lora}


def direction_confusions(gold: Mapping[str, str], predictions: Mapping[str, str]) -> dict[str, int]:
    """FORWARD predicted as BACKWARD and the reverse, counted separately."""
    _check_labels(gold, predictions)
    return {
        "forward_as_backward": sum(
            g == "FORWARD_ENTAILMENT" and predictions[k] == "BACKWARD_ENTAILMENT" for k, g in gold.items()
        ),
        "backward_as_forward": sum(
            g == "BACKWARD_ENTAILMENT" and predictions[k] == "FORWARD_ENTAILMENT" for k, g in gold.items()
        ),
    }


def negative_on_reversible(predictions: Mapping[str, str], pairs: Mapping[str, list[Instance]]) -> int:
    """Reversible pairs answered NEGATIVE_OTHER in at least one order."""
    return sum(
        any(predictions[member.instance_id] == "NEGATIVE_OTHER" for member in members)
        for members in pairs.values()
        if len(members) == 2
    )


def confusion_matrix(gold: Mapping[str, str], predictions: Mapping[str, str]) -> pd.DataFrame:
    """Counts with gold labels as rows and predicted labels as columns, in ``LABELS`` order."""
    _check_labels(gold, predictions)
    matrix = pd.DataFrame(0, index=list(LABELS), columns=list(LABELS))
    for key, label in gold.items():
        matrix.loc[label, predictions[key]] += 1
    matrix.index.name, matrix.columns.name = "gold", "predicted"
    return matrix


def label_scores(gold: Mapping[str, str], predictions: Mapping[str, str]) -> dict[str, dict]:
    """Precision, recall, F1, false positives, false negatives and support per label."""
    matrix = confusion_matrix(gold, predictions).to_numpy()
    scores = {}
    for k, label in enumerate(LABELS):
        tp = int(matrix[k, k])
        fp = int(matrix[:, k].sum()) - tp
        fn = int(matrix[k, :].sum()) - tp
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        scores[label] = {
            "precision": precision, "recall": recall, "f1": f1,
            "false_positives": fp, "false_negatives": fn, "support": tp + fn,
        }
    return scores


# --- probabilities ------------------------------------------------------------------------------


def labels_from_probabilities(probabilities: pd.DataFrame) -> dict[str, str]:
    """The most likely label of each row (index: instance id); ties go to the earlier label."""
    best = probabilities[list(LABELS)].to_numpy().argmax(axis=1)
    return {instance_id: LABELS[k] for instance_id, k in zip(probabilities.index, best)}


def symmetrize_with_twins(probabilities: pd.DataFrame, instances: Sequence[Instance]) -> pd.DataFrame:
    """Twin-only symmetrized decoding of single-order probabilities (deviation D2).

    Each reversible instance's row is averaged with its twin's row mapped through the reversal
    permutation. The twin is found through ``Instance.reverse_pair_id``, never by text. An
    instance without a twin (NEGATIVE_OTHER in the released data) keeps its own row.
    """
    frame = probabilities[list(LABELS)]
    by_id = {instance.instance_id: instance for instance in instances}
    result = frame.copy()
    for instance_id in frame.index:
        instance = by_id[instance_id]
        twin_id = instance.reverse_pair_id
        if twin_id is None:
            continue
        if twin_id not in frame.index or by_id.get(twin_id) is None or by_id[twin_id].reverse_pair_id != instance_id:
            raise ValueError(f"instance {instance_id!r} has no reciprocal twin {twin_id!r} in the probabilities")
        result.loc[instance_id] = symmetrize(frame.loc[instance_id].to_numpy(), frame.loc[twin_id].to_numpy())
    return result
