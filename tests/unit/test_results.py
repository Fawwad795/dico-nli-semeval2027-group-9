"""Tests for the Assignment 3 results computations: seed summaries, matched comparisons,
contrasts, verdicts and the secondary measures."""

import math

import numpy as np
import pandas as pd
import pytest

from dico_nli.data import LABELS, Instance, group_pairs, load_reference, read_instances
from tests.support import DATA_CLONE, FIXTURE_REFERENCE

requires_dev_data = pytest.mark.skipif(
    not (DATA_CLONE / "final_data" / "dev").exists(),
    reason="the task repository is not cloned at datasets/dico-nli; see datasets/dico-nli.json",
)


def _instances():
    return read_instances(FIXTURE_REFERENCE)


def _gold(instances):
    return {instance.instance_id: instance.label for instance in instances}


def _noisy(instances, seed, rate=0.4):
    rng = np.random.default_rng(seed)
    return {
        instance.instance_id: (
            LABELS[int(rng.integers(0, len(LABELS)))] if rng.random() < rate else instance.label
        )
        for instance in instances
    }


class TestSeedSummary:
    def test_mean_and_sample_standard_deviation_by_hand(self):
        from dico_nli.results import seed_summary

        rows = [
            {"seed": 13, "weighted_f1": 0.80, "hard_cons": 0.70},
            {"seed": 42, "weighted_f1": 0.82, "hard_cons": 0.74},
            {"seed": 1234, "weighted_f1": 0.84, "hard_cons": 0.72},
        ]
        summary = seed_summary(rows)

        assert summary["weighted_f1"]["mean"] == pytest.approx(0.82)
        # deviations -0.02, 0, 0.02: sum of squares 0.0008, over n - 1 = 2 gives 0.0004
        assert summary["weighted_f1"]["std"] == pytest.approx(0.02)
        assert summary["hard_cons"]["mean"] == pytest.approx(0.72)
        assert summary["hard_cons"]["std"] == pytest.approx(0.02)
        assert summary["weighted_f1"]["per_seed"] == {13: 0.80, 42: 0.82, 1234: 0.84}

    def test_single_run_has_no_spread(self):
        from dico_nli.results import seed_summary

        summary = seed_summary([{"seed": 13, "weighted_f1": 0.5}])

        assert summary["weighted_f1"]["mean"] == 0.5
        assert summary["weighted_f1"]["std"] is None

    def test_rejects_duplicate_seeds(self):
        from dico_nli.results import seed_summary

        with pytest.raises(ValueError, match="duplicate"):
            seed_summary([{"seed": 13, "x": 1.0}, {"seed": 13, "x": 2.0}])


class TestMetricValue:
    @pytest.mark.parametrize("metric", ["weighted_f1", "macro_f1", "soft_cons", "hard_cons"])
    def test_matches_stats_metrics(self, metric):
        from dico_nli.results import metric_value
        from dico_nli.stats import METRICS

        instances = _instances()
        predictions = _noisy(instances, seed=3)
        expected = METRICS[metric](_gold(instances), predictions, group_pairs(instances))

        assert metric_value(instances, predictions, metric) == pytest.approx(expected, abs=1e-12)

    def test_accuracy_and_label_f1(self):
        from dico_nli.results import metric_value

        instances = _instances()
        predictions = _gold(instances)
        first = instances[0].instance_id
        predictions[first] = "NEGATIVE_OTHER"

        assert metric_value(instances, predictions, "accuracy") == pytest.approx(11 / 12)
        assert metric_value(instances, _gold(instances), "f1_NEGATIVE_OTHER") == pytest.approx(1.0)

    def test_unknown_metric(self):
        from dico_nli.results import metric_value

        instances = _instances()
        with pytest.raises(ValueError, match="unknown metric"):
            metric_value(instances, _gold(instances), "bleu")


class TestBootstrapContrast:
    @pytest.mark.parametrize("metric", ["weighted_f1", "soft_cons", "hard_cons", "macro_f1"])
    def test_two_systems_equal_stats_bootstrap_difference(self, metric):
        from dico_nli.results import bootstrap_contrast
        from dico_nli.stats import bootstrap_difference

        instances = _instances()
        a, b = _noisy(instances, seed=1), _noisy(instances, seed=2)

        expected = bootstrap_difference(instances, a, b, metric, n_resamples=300, seed=13)
        observed = bootstrap_contrast(instances, [a, b], (1, -1), metric, n_resamples=300, seed=13)

        assert observed == pytest.approx(expected, abs=1e-12)

    def test_four_way_contrast_observed_value(self):
        from dico_nli.results import bootstrap_contrast, metric_value

        instances = _instances()
        systems = [_noisy(instances, seed=s) for s in (1, 2, 3, 4)]
        weights = (1, -1, -1, 1)
        expected = sum(w * metric_value(instances, p, "weighted_f1") for w, p in zip(weights, systems))

        observed, low, high = bootstrap_contrast(instances, systems, weights, "weighted_f1", n_resamples=200)

        assert observed == pytest.approx(expected)
        assert low <= high

    def test_identical_systems_give_a_zero_interval(self):
        from dico_nli.results import bootstrap_contrast

        instances = _instances()
        a = _noisy(instances, seed=1)

        assert bootstrap_contrast(instances, [a, a], (1, -1), "hard_cons", n_resamples=50) == (0.0, 0.0, 0.0)

    def test_weights_must_match_systems(self):
        from dico_nli.results import bootstrap_contrast

        instances = _instances()
        with pytest.raises(ValueError, match="weights"):
            bootstrap_contrast(instances, [_gold(instances)], (1, -1), "weighted_f1")


class TestCompareMatched:
    def test_per_seed_differences_and_spread(self):
        from dico_nli.results import compare_matched, metric_value
        from dico_nli.stats import mcnemar_exact

        instances = _instances()
        gold = _gold(instances)
        a = {13: _noisy(instances, 1), 42: _noisy(instances, 2), 1234: _noisy(instances, 3)}
        b = {13: _noisy(instances, 4), 42: _noisy(instances, 5), 1234: _noisy(instances, 6)}

        result = compare_matched(instances, a, b, ["weighted_f1"], n_resamples=100)["weighted_f1"]

        differences = [
            metric_value(instances, a[s], "weighted_f1") - metric_value(instances, b[s], "weighted_f1")
            for s in (13, 42, 1234)
        ]
        assert [row.seed for row in result.per_seed] == [13, 42, 1234]
        assert [row.difference for row in result.per_seed] == pytest.approx(differences)
        assert result.mean == pytest.approx(np.mean(differences))
        assert result.std == pytest.approx(np.std(differences, ddof=1))
        assert result.per_seed[0].p_value == mcnemar_exact(gold, a[13], b[13])[2]
        assert all(row.low <= row.difference <= row.high or row.low <= row.high for row in result.per_seed)

    def test_fixed_reference_is_compared_with_every_seed(self):
        from dico_nli.results import compare_matched

        instances = _instances()
        zero_shot = _noisy(instances, 9)
        a = {13: _noisy(instances, 1), 42: _noisy(instances, 2)}

        result = compare_matched(instances, a, zero_shot, ["hard_cons"], n_resamples=50)["hard_cons"]

        assert [row.seed for row in result.per_seed] == [13, 42]

    def test_seeds_must_match(self):
        from dico_nli.results import compare_matched

        instances = _instances()
        with pytest.raises(ValueError, match="seeds"):
            compare_matched(instances, {13: _gold(instances)}, {42: _gold(instances)}, ["weighted_f1"])


class TestVerdict:
    def test_shown_higher(self):
        from dico_nli.results import verdict

        result = verdict([(0.01, 0.05), (0.02, 0.06), (0.005, 0.04)], mean=0.03, std=0.01)
        assert result.direction == "shown, A higher"

    def test_shown_lower_on_negative_difference(self):
        from dico_nli.results import verdict

        result = verdict([(-0.05, -0.01), (-0.06, -0.02), (-0.04, -0.005)], mean=-0.03, std=0.01)
        assert result.direction == "shown, A lower"
        assert not result.non_inferior

    def test_spread_larger_than_mean_is_not_shown(self):
        from dico_nli.results import verdict

        result = verdict([(0.01, 0.05), (0.02, 0.06), (0.005, 0.04)], mean=0.03, std=0.04)
        assert result.direction == "not shown"

    def test_mean_equal_to_spread_is_not_shown(self):
        from dico_nli.results import verdict

        assert verdict([(0.01, 0.05)] * 3, mean=0.03, std=0.03).direction == "not shown"

    def test_interval_touching_zero_does_not_exclude_it(self):
        from dico_nli.results import verdict

        result = verdict([(0.0, 0.05), (0.02, 0.06), (0.01, 0.04)], mean=0.03, std=0.01)
        assert result.direction == "not shown"

    def test_mixed(self):
        from dico_nli.results import verdict

        result = verdict([(0.01, 0.05), (-0.06, -0.02), (-0.01, 0.04)], mean=0.0, std=0.04)
        assert result.direction == "mixed"

    def test_single_run_decides_alone(self):
        from dico_nli.results import verdict

        assert verdict([(0.01, 0.05)], mean=0.03, std=None).direction == "shown, A higher"
        assert verdict([(-0.01, 0.05)], mean=0.02, std=None).direction == "not shown"

    def test_non_inferior_and_equivalent_margins(self):
        from dico_nli.results import verdict

        inside = verdict([(-0.019, 0.019), (-0.01, 0.01), (-0.015, 0.0)], mean=0.0, std=0.01)
        assert inside.non_inferior and inside.equivalent

        wide_above = verdict([(-0.019, 0.05), (-0.01, 0.01), (-0.015, 0.0)], mean=0.0, std=0.01)
        assert wide_above.non_inferior and not wide_above.equivalent

        on_margin = verdict([(-0.02, 0.01), (-0.01, 0.01), (-0.015, 0.0)], mean=0.0, std=0.01)
        assert not on_margin.non_inferior and not on_margin.equivalent

    def test_needs_intervals(self):
        from dico_nli.results import verdict

        with pytest.raises(ValueError):
            verdict([], mean=0.0, std=None)


class TestSmallMeasures:
    def test_recovered_share(self):
        from dico_nli.results import recovered_share

        shares = recovered_share({13: 0.6, 42: 0.5}, 0.2, {13: 0.8, 42: 1.0})
        assert shares == pytest.approx({13: 4 / 6, 42: 0.375})

    def test_recovered_share_seeds_must_match(self):
        from dico_nli.results import recovered_share

        with pytest.raises(ValueError, match="seeds"):
            recovered_share({13: 0.6}, 0.2, {42: 0.8})

    def test_direction_confusions_are_counted_separately(self):
        from dico_nli.results import direction_confusions

        gold = {"a": "FORWARD_ENTAILMENT", "b": "FORWARD_ENTAILMENT", "c": "BACKWARD_ENTAILMENT", "d": "EQUIVALENCE"}
        predictions = {"a": "BACKWARD_ENTAILMENT", "b": "BACKWARD_ENTAILMENT", "c": "FORWARD_ENTAILMENT", "d": "BACKWARD_ENTAILMENT"}

        assert direction_confusions(gold, predictions) == {"forward_as_backward": 2, "backward_as_forward": 1}

    def test_negative_on_reversible_counts_pairs_not_instances(self):
        from dico_nli.results import negative_on_reversible

        instances = _instances()
        pairs = group_pairs(instances)
        predictions = _gold(instances)
        reversible = [members for members in pairs.values() if len(members) == 2]
        first, second = reversible[0]
        predictions[first.instance_id] = "NEGATIVE_OTHER"
        predictions[second.instance_id] = "NEGATIVE_OTHER"
        predictions[reversible[1][1].instance_id] = "NEGATIVE_OTHER"

        assert negative_on_reversible(predictions, pairs) == 2

    def test_confusion_matrix_rows_are_gold(self):
        from dico_nli.results import confusion_matrix

        gold = {"a": "FORWARD_ENTAILMENT", "b": "NEGATIVE_OTHER"}
        predictions = {"a": "BACKWARD_ENTAILMENT", "b": "NEGATIVE_OTHER"}
        matrix = confusion_matrix(gold, predictions)

        assert list(matrix.index) == list(LABELS) and list(matrix.columns) == list(LABELS)
        assert matrix.loc["FORWARD_ENTAILMENT", "BACKWARD_ENTAILMENT"] == 1
        assert matrix.loc["NEGATIVE_OTHER", "NEGATIVE_OTHER"] == 1
        assert matrix.to_numpy().sum() == 2

    def test_label_scores_per_label(self):
        from dico_nli.results import label_scores

        gold = {"a": "EQUIVALENCE", "b": "EQUIVALENCE", "c": "NEGATIVE_OTHER", "d": "FORWARD_ENTAILMENT"}
        predictions = {"a": "EQUIVALENCE", "b": "NEGATIVE_OTHER", "c": "NEGATIVE_OTHER", "d": "FORWARD_ENTAILMENT"}
        scores = label_scores(gold, predictions)

        assert scores["EQUIVALENCE"]["precision"] == 1.0
        assert scores["EQUIVALENCE"]["recall"] == 0.5
        assert scores["NEGATIVE_OTHER"]["precision"] == 0.5
        assert scores["NEGATIVE_OTHER"]["f1"] == pytest.approx(2 / 3)
        assert scores["BACKWARD_ENTAILMENT"] == {
            "precision": 0.0, "recall": 0.0, "f1": 0.0, "false_positives": 0, "false_negatives": 0, "support": 0
        }
        assert scores["EQUIVALENCE"]["false_negatives"] == 1
        assert scores["NEGATIVE_OTHER"]["false_positives"] == 1


class TestSelectLambda:
    def test_highest_mean_wins(self):
        from dico_nli.results import select_lambda

        assert select_lambda({0.25: 0.79, 0.5: 0.78, 1.0: 0.80}) == 1.0

    def test_exact_tie_goes_to_the_smaller_lambda(self):
        from dico_nli.results import select_lambda

        assert select_lambda({2.0: 0.8, 0.5: 0.8, 1.0: 0.7}) == 0.5

    def test_nearly_equal_means_are_compared_at_full_precision(self):
        from dico_nli.results import select_lambda

        assert select_lambda({0.5: 0.8, 1.0: 0.8 + 1e-15}) == 1.0

    def test_recorded_wave_a_means_choose_two(self):
        import json

        from dico_nli.experiments import EXPERIMENTS_ROOT
        from dico_nli.results import select_lambda

        record = json.loads(
            (EXPERIMENTS_ROOT / "2026-11-25-decoder-final-track1" / "lambda_selection.json").read_text(encoding="utf-8")
        )
        means = {float(key): value for key, value in record["mean_validation_weighted_f1_single"].items()}

        assert select_lambda(means) == 2.0 == record["chosen_lambda"]


def _frame(rows):
    return pd.DataFrame(rows, columns=["instance_id", *LABELS]).set_index("instance_id")


class TestSymmetrizeWithTwins:
    def _pair(self):
        return [
            Instance("p__original", "p", "a", "b", "FORWARD_ENTAILMENT", "p__flipped"),
            Instance("p__flipped", "p", "b", "a", "BACKWARD_ENTAILMENT", "p__original"),
            Instance("n__original", "n", "c", "d", "NEGATIVE_OTHER", None),
        ]

    def test_averages_with_the_permuted_twin(self):
        from dico_nli.results import symmetrize_with_twins

        probabilities = _frame([
            ("p__original", 0.1, 0.5, 0.3, 0.1),
            ("p__flipped", 0.2, 0.1, 0.6, 0.1),
            ("n__original", 0.1, 0.2, 0.3, 0.4),
        ])
        result = symmetrize_with_twins(probabilities, self._pair())

        assert result.loc["p__original"].tolist() == pytest.approx([0.15, 0.55, 0.2, 0.1])
        assert result.loc["p__flipped"].tolist() == pytest.approx([0.15, 0.2, 0.55, 0.1])
        assert result.loc["n__original"].tolist() == pytest.approx([0.1, 0.2, 0.3, 0.4])
        assert list(result.index) == list(probabilities.index)

    def test_missing_twin_is_an_error(self):
        from dico_nli.results import symmetrize_with_twins

        probabilities = _frame([("p__original", 0.1, 0.5, 0.3, 0.1), ("n__original", 0.1, 0.2, 0.3, 0.4)])
        with pytest.raises(ValueError, match="twin"):
            symmetrize_with_twins(probabilities, self._pair())

    @requires_dev_data
    def test_dev_twins_follow_the_reversal_rule(self):
        from dico_nli.method.reversal import reverse_with_negative
        from dico_nli.results import labels_from_probabilities, symmetrize_with_twins

        dev = load_reference(1, "dev")
        by_id = {instance.instance_id: instance for instance in dev}
        reversible = [instance for instance in dev if instance.reverse_pair_id]
        twins = [by_id[instance.reverse_pair_id] for instance in reversible]
        assert len(reversible) == 554
        assert all(twin.reverse_pair_id == instance.instance_id for instance, twin in zip(reversible, twins))

        rng = np.random.default_rng(13)
        raw = rng.dirichlet(np.ones(len(LABELS)), size=len(dev))
        probabilities = pd.DataFrame(raw, columns=list(LABELS), index=[instance.instance_id for instance in dev])
        labels = labels_from_probabilities(symmetrize_with_twins(probabilities, dev))

        for instance, twin in zip(reversible, twins):
            assert labels[twin.instance_id] == reverse_with_negative(labels[instance.instance_id])
        for instance in dev:
            if instance.reverse_pair_id is None:
                assert labels[instance.instance_id] == LABELS[int(probabilities.loc[instance.instance_id].to_numpy().argmax())]


def test_labels_from_probabilities_breaks_ties_in_label_order():
    from dico_nli.results import labels_from_probabilities

    probabilities = _frame([("x", 0.1, 0.4, 0.4, 0.1), ("y", 0.0, 0.0, 0.0, 1.0)])
    assert labels_from_probabilities(probabilities) == {"x": "FORWARD_ENTAILMENT", "y": "NEGATIVE_OTHER"}


def test_nan_is_never_a_spread():
    from dico_nli.results import seed_summary

    summary = seed_summary([{"seed": 1, "x": 0.1}, {"seed": 2, "x": 0.3}])
    assert not math.isnan(summary["x"]["std"])
