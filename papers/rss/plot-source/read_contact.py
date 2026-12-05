"""Rebuild the bottom summary panel of Fig. 3 from the released Sawyer pair records."""
import argparse
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np


HERE = Path(__file__).resolve().parent
TABLE = HERE / "read-contact-pairs.csv"
MEASUREMENTS = HERE / "contact-pair-measurements.csv"
FIGURE = HERE.parent / "figures/read-contact.pdf"
FIELDS = ("seed", "offset", "lead", "changed_write", "changed_contact", "none_success", "read_success")
INK = "#19262d"
BLUE = "#006080"
RUST = "#a44932"
SLATE = "#7a888e"
GRID = "#dfe4e6"


def read(path):
    with path.open(encoding="utf8", newline="") as stream:
        rows = [{k: int(row[k]) for k in FIELDS} for row in csv.DictReader(stream)]
    assert len(rows) == len(set((r["seed"], r["offset"], r["lead"]) for r in rows)) == 216
    assert all(r[k] in (0, 1) for r in rows for k in FIELDS[3:])
    assert len({r["seed"] for r in rows}) == 24
    assert {r["offset"] for r in rows} == {-24, 0, 24} and {r["lead"] for r in rows} == {1, 5, 12}
    return rows


def load_measurements(rows):
    with MEASUREMENTS.open(encoding="utf8", newline="") as stream:
        meas = list(csv.DictReader(stream))
    assert len(meas) == 216
    by_key = {(r["seed"], r["offset"], r["lead"]): r for r in rows}
    for m in meas:
        key = (int(m["seed"]), int(m["offset"]), int(m["lead"]))
        ref = by_key[key]
        assert int(m["changed_write"]) == ref["changed_write"] == 1
        assert int(m["changed_contact"]) == ref["changed_contact"]
        assert int(m["none_success"]) == ref["none_success"]
        assert int(m["read_success"]) == ref["read_success"]
    return meas


def figure(rows):
    meas = load_measurements(rows)
    none_d = np.array([float(m["none_goal_distance_mm"]) for m in meas])
    read_d = np.array([float(m["read_goal_distance_mm"]) for m in meas])
    net = np.array([int(m["net"]) for m in meas])
    cc = np.array([int(m["changed_contact"]) for m in meas])
    offs = np.array([int(m["offset"]) for m in meas])

    fig = plt.figure(figsize=(3.43, 1.82))
    ax = fig.add_axes([0.135, 0.195, 0.445, 0.615])
    ax_bar = fig.add_axes([0.705, 0.23, 0.285, 0.545])

    # Square-root coordinates keep the 50 mm success threshold well resolved while showing all 216 pairs.
    s = np.sqrt
    thresh = s(50.0)
    lim = s(420.0)

    # Light quadrant fills for Saved (none > 50, read < 50) and Broken (none < 50, read > 50).
    ax.add_patch(Rectangle((thresh, 0), lim - thresh, thresh, facecolor="#e4f2f4", edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((0, thresh), thresh, lim - thresh, facecolor="#f9eae5", edgecolor="none", zorder=0))
    ax.plot([0, lim], [0, lim], color="#b9c3c7", lw=0.65, ls=":", zorder=1)
    ax.axvline(thresh, color=SLATE, lw=0.65, ls="--", zorder=1)
    ax.axhline(thresh, color=SLATE, lw=0.65, ls="--", zorder=1)

    # Plot unchanged pairs first, then flips on top.
    for is_cc, marker, ms in ((0, "o", 2.15), (1, "o", 2.15)):
        mask = (net == 0) & (cc == is_cc)
        ax.scatter(
            s(none_d[mask]), s(read_d[mask]),
            s=8.5 if is_cc else 7.5,
            facecolors="#9aa7ac" if is_cc else "white",
            edgecolors="#707e84",
            linewidths=0.45,
            alpha=0.72,
            zorder=2,
        )
    for outcome, color in ((1, BLUE), (-1, RUST)):
        for is_cc in (0, 1):
            mask = (net == outcome) & (cc == is_cc)
            ax.scatter(
                s(none_d[mask]), s(read_d[mask]),
                s=22 if is_cc else 20,
                facecolors=color if is_cc else "white",
                edgecolors=color,
                linewidths=0.95,
                zorder=4,
            )

    ticks = [0, 50, 150, 400]
    ax.set_xlim(0, lim)
    ax.set_ylim(0, lim)
    ax.set_xticks([s(t) for t in ticks])
    ax.set_xticklabels([str(t) for t in ticks])
    ax.set_yticks([s(t) for t in ticks])
    ax.set_yticklabels([str(t) for t in ticks])
    ax.set_xlabel("No-read distance (mm)", fontsize=6.9, labelpad=1.6)
    ax.set_ylabel("One-read distance (mm)", fontsize=6.9, labelpad=1.5)
    ax.set_title(r"\textbf{All 216 pairs} ($\sqrt{\mathrm{mm}}$ scale)", fontsize=7.1, pad=3.2, color=INK)
    ax.text(lim * 0.96, thresh * 0.22, r"\textbf{Saved 6}", ha="right", va="bottom", fontsize=6.4, color=BLUE)
    ax.text(thresh * 0.08, lim * 0.96, r"\textbf{Broken}" + "\n" + r"\textbf{12}", ha="left", va="top", fontsize=6.4, color=RUST)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=6.6, length=2, pad=1.2)

    # Right subpanel: Saved vs Broken flips split by object offset.
    offsets_ordered = [24, 0, -24]
    y_pos = np.arange(len(offsets_ordered))
    saved_counts = [int(((offs == o) & (net == 1)).sum()) for o in offsets_ordered]
    broken_counts = [int(((offs == o) & (net == -1)).sum()) for o in offsets_ordered]
    assert sum(saved_counts) == 6 and sum(broken_counts) == 12

    ax_bar.axvline(0, color=INK, lw=0.65, zorder=2)
    ax_bar.barh(y_pos, saved_counts, height=0.52, color=BLUE, edgecolor="none", zorder=3)
    ax_bar.barh(y_pos, [-b for b in broken_counts], height=0.52, color=RUST, edgecolor="none", zorder=3)
    for y, sv, br in zip(y_pos, saved_counts, broken_counts):
        if sv > 0:
            ax_bar.text(sv + 0.35, y, f"+{sv}", ha="left", va="center", fontsize=6.5, color=BLUE)
        if br > 0:
            ax_bar.text(-br - 0.35, y, f"$-${br}", ha="right", va="center", fontsize=6.5, color=RUST)
    ax_bar.set_yticks(y_pos)
    ax_bar.set_yticklabels([r"$+24$", r"$0$", r"$-24$"])
    ax_bar.invert_yaxis()
    ax_bar.set_xlim(-9.8, 7.6)
    ax_bar.set_xticks([-6, 0, 6])
    ax_bar.set_xticklabels([r"$-6$", "0", "+6"])
    ax_bar.set_xlabel("Flips (broken / saved)", fontsize=6.6, labelpad=1.6)
    ax_bar.set_title(r"\textbf{Flips by offset (mm)}", fontsize=7.0, pad=3.2, color=INK)
    ax_bar.spines[["top", "right", "left"]].set_visible(False)
    ax_bar.tick_params(axis="y", length=0, pad=2.0, labelsize=6.6)
    ax_bar.tick_params(axis="x", length=2, pad=1.2, labelsize=6.5)
    ax_bar.grid(axis="x", color=GRID, lw=0.45)
    ax_bar.set_axisbelow(True)

    # Compact top legend for filled vs open markers (first-contact change).
    handles = [
        Line2D([], [], ls="none", marker="o", ms=3.8, mfc=INK, mec=INK, mew=0.7, label=r"Contact $\Delta$ (105; 4S/8B)"),
        Line2D([], [], ls="none", marker="o", ms=3.8, mfc="white", mec=INK, mew=0.7, label=r"No contact $\Delta$ (111; 2S/4B)"),
    ]
    fig.legend(
        handles=handles, loc="upper center", bbox_to_anchor=(0.51, 1.015),
        ncol=2, frameon=False, fontsize=6.35, handletextpad=0.25, columnspacing=0.85,
    )
    return fig


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    rows = read(args.source or TABLE)
    if args.source:
        with TABLE.open("w", encoding="utf8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    with mpl.rc_context({"text.usetex": True, "font.family": "sans-serif",
                         "font.sans-serif": ["Helvetica"], "axes.linewidth": 0.55}):
        fig = figure(rows)
        fig.savefig(FIGURE, metadata={"Creator": "Matplotlib", "CreationDate": None, "ModDate": None})
        plt.close(fig)
