"""Plot the mirrored pair from the archived Sawyer layout selected by its outcomes."""
import csv
import json
from hashlib import sha256
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np


HERE = Path(__file__).resolve().parent
ARCHIVE_HASH = "1666ed6d3a4aa86d8bb26b0076dbc5547b63b10fcdb7b3d1f86dab17558cf67d"
BLUE, RUST, INK = "#006080", "#a44932", "#19262d"


def select_pair():
    groups = {}
    with (HERE / "read-contact-pairs.csv").open(newline="", encoding="utf8") as stream:
        for row in csv.DictReader(stream):
            key = int(row["seed"]), int(row["lead"])
            score = int(row["read_success"]) - int(row["none_success"])
            groups.setdefault(key, {})[int(row["offset"])] = score
    key = min(k for k, offsets in groups.items() if {offsets[-24], offsets[24]} == {-1, 1})
    return key, sorted((-24, 24), key=groups[key].get, reverse=True)


def fixed_goal(archive):
    # All branches use the same 3-D goal. Check the reconstruction against every row.
    keys = [key[:-4] for key in archive.files if key.endswith("_obj")]
    pos = np.concatenate([archive[key + "_obj"] for key in keys])
    dist = np.concatenate([archive[key + "_target_dist"] for key in keys])
    rhs = np.sum(pos**2, axis=1) - np.sum(pos[0]**2) - (dist**2 - dist[0]**2)
    goal, _, rank, _ = np.linalg.lstsq(2*(pos-pos[0]), rhs, rcond=None)
    assert rank == 3
    np.testing.assert_allclose(np.linalg.norm(pos-goal, axis=1), dist, atol=1e-10, rtol=0)
    return goal


def endpoint_views(archive, seed, read_step):
    manifest = json.loads((HERE / "paired-push-endpoint-frames.json").read_bytes())
    assert manifest["seed"] == seed and manifest["archive_sha256"] == ARCHIVE_HASH
    assert manifest["step_zero_based"] == 149 and manifest["compared_steps_per_branch"] == 150
    records = {row["source_prefix"]: row for row in manifest["images"]}
    # Fixed pixel window and magnification in both views of the negative offset.
    left, top, right, bottom = 178, 145, 552, 359
    width = right - left
    gap = 12
    panel_width = 2 * width + gap
    fig = plt.figure(figsize=(3.43, 3.43 * (bottom - top) / panel_width))
    for index, (tag, tick, expected_success) in enumerate([("-24_none", None, 1), ("-24_5", read_step, 0)]):
        row = records[tag]
        path = HERE / row["file"]
        assert sha256(path.read_bytes()).hexdigest() == row["sha256"]
        assert row["read_tick"] == tick
        assert int(archive[tag + "_success"][-1]) == expected_success == row["success"]
        np.testing.assert_allclose(1000 * archive[tag + "_target_dist"][-1], row["final_distance_mm"])
        image = plt.imread(path)
        assert image.shape[:2] == (manifest["height"], manifest["width"])
        ax = fig.add_axes([index * (width + gap) / panel_width, 0, width / panel_width, 1])
        ax.imshow(image[top:bottom, left:right], interpolation="none")
        ax.set_axis_off()
    fig.savefig(HERE.parent / "figures/sawyer-push-terminal-views.pdf",
                metadata={"CreationDate": None, "ModDate": None, "Creator": "Matplotlib"})
    plt.close(fig)


def main():
    (seed, lead), offsets = select_pair()
    path = HERE / f"sawyer-layout-{seed}.npz"
    assert sha256(path.read_bytes()).hexdigest() == ARCHIVE_HASH
    fig, axes = plt.subplots(1, 2, figsize=(3.43, 1.99), sharey=True, layout=None)
    fig.subplots_adjust(left=.145, right=.99, bottom=.205, top=.78, wspace=.18)
    keys = [
        Line2D([], [], lw=1.45, color=BLUE, label="One read"),
        Line2D([], [], lw=1.3, color=RUST, ls="--", label="No read"),
        Line2D([], [], color=INK, ls="", marker="*", ms=6.5, label="Goal"),
        Line2D([], [], color=INK, ls="", marker="s", ms=3.2, mfc="white", label="Start"),
    ]
    fig.legend(handles=keys, frameon=False, loc="upper center", ncol=4, fontsize=7.1,
               handlelength=1.28, handletextpad=.35, columnspacing=.95, borderpad=.1)
    with np.load(path, allow_pickle=False) as archive:
        goal = fixed_goal(archive)
        assert (seed, lead, offsets) == (9123600, 5, [24, -24])
        endpoint_views(archive, seed, read_step=36)
        for i, (ax, offset) in enumerate(zip(axes, offsets)):
            for tag, color, style, expected in ((f"{offset}_{lead}", BLUE, "-", int(i == 0)),
                                                (f"{offset}_none", RUST, "--", int(i == 1))):
                positions = 1000*(archive[tag + "_obj"] - goal)
                assert len(positions) == 150 and int(archive[tag + "_success"][-1]) == expected
                ax.plot(*positions[:, :2].T, color=color, ls=style, lw=1.4)
                ax.plot(*positions[-1, :2], marker="o", color=color, ms=3)
            ax.plot(*positions[0, :2], marker="s", color=INK, mfc="white", ms=3.2)
            ax.plot(0, 0, marker="*", color=INK, ms=6.5)
            name = "Rescue" if i == 0 else "Loss"
            ax.set_title(rf"\textbf{{{name}}} (${{{offset:+d}}}$ mm)", fontsize=7.8, pad=2.9)
            ax.set(xlim=(-62, 74), ylim=(-179, 12), aspect="equal",
                   xticks=(-50, 0, 50), yticks=(-150, -100, -50, 0))
            ax.spines[["top", "right"]].set_visible(False)
            ax.grid(lw=.4, color="#d9dedf")
            ax.tick_params(labelsize=7.05, length=2, pad=1)
    axes[0].set_ylabel(r"$y$ from goal (mm)", fontsize=7.15, labelpad=1.4)
    fig.text(.55, .025, r"$x$ from goal (mm)", ha="center", fontsize=7.3)
    fig.savefig(HERE.parent / "figures/paired-push-paths.pdf",
                metadata={"CreationDate": None, "ModDate": None, "Creator": "Matplotlib"})
    plt.close(fig)


if __name__ == "__main__":
    with mpl.rc_context({"text.usetex": True, "font.family": "sans-serif",
                         "font.sans-serif": ["Helvetica"], "axes.linewidth": .55}):
        main()
