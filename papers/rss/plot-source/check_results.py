"""Recompute post-hoc sensitivity analyses from the released layout and pair records."""
import csv
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent


def load(name):
    with (HERE / name).open(newline="", encoding="utf8") as stream:
        return list(csv.DictReader(stream))


def contact_check():
    pairs = load("contact-pair-measurements.csv")
    flips = np.array([bool(int(row["changed_terminal"])) for row in pairs])
    for threshold, expected in [(1, (124, 15)), (2, (105, 12)), (4, (79, 6))]:
        flagged = np.array([
            row["first_none"] != row["first_read"] or float(row["first_point_mm"] or "nan") >= threshold
            for row in pairs
        ])
        assert (int(flagged.sum()), int((flagged & flips).sum())) == expected
    groups = {}
    for row in pairs:
        groups.setdefault(int(row["seed"]), []).append(int(row["net"]))
    layout_net = [np.mean(groups[seed]) for seed in sorted(groups)]
    rng = np.random.default_rng(211211)
    draws = 100 * rng.choice(layout_net, (20000, len(layout_net))).mean(axis=1)
    np.testing.assert_allclose(np.quantile(draws, [.025, .975]), [-5.56, -.46], atol=.005)


def prediction_check():
    records = load("write-prediction-layouts.csv")
    methods = ("observable_tree", "nominal")
    rng = np.random.default_rng(20261122)
    totals = {method: np.zeros((20000, 4), dtype=int) for method in methods}
    for task in sorted({row["task"] for row in records}):
        group = [row for row in records if row["task"] == task]
        seeds = sorted({int(row["seed"]) for row in group})
        assert len(seeds) == 8
        indices = rng.integers(0, len(seeds), (20000, len(seeds)))
        for method in methods:
            rows = {int(row["seed"]): row for row in group if row["method"] == method}
            counts = np.array([[int(rows[seed][field]) for field in ("tp", "fn", "tn", "fp")]
                               for seed in seeds])
            totals[method] += counts[indices].sum(axis=1)
    scores = {}
    for method, values in totals.items():
        tp, fn, tn, fp = values.T
        scores[method] = .5 * (tp / (tp + fn) + tn / (tn + fp))
    difference = 100 * (scores[methods[0]] - scores[methods[1]])
    np.testing.assert_allclose(np.quantile(difference, [.025, .975]), [3.91, 6.75], atol=.005)


if __name__ == "__main__":
    contact_check()
    prediction_check()
    print("Reproduced contact thresholds and paired layout intervals.")
