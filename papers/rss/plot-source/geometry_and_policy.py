"""Render two comparisons directly from native setter and episode records."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
INK, BLUE, RUST, GRAY = "#19262d", "#006080", "#a44932", "#bec7c9"
META = {"Creator": "Matplotlib", "CreationDate": None, "ModDate": None}


def records(name, digest):
    path = HERE / name
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


def geometry():
    rows = records("sawyer-native-writes.csv",
                   "6db2ac576dbab0e857383651eecf2a3f134e105cb650b48b25a4c3dad2e06c1f")
    assert len(rows) == 1088
    cases = [('interior','Interior'),('wide','Wide interval'),('unreachable','Out of reach'),
             ('known','Known origin'),('common_wall','Common wall'),('lower_clip','Lower clip'),
             ('upper_clip','Upper clip'),('joint','Three axes')]
    with (HERE/'sawyer-predicted-losses.csv').open(encoding='ascii') as f:
        predictions = list(csv.DictReader(f))
    groups = defaultdict(list)
    for r in rows:
        groups[r['case'],r['task'],r['seed'],r['read']].append(float(r['loss_mm2']))
    assert len(predictions)==32
    for r in predictions:
        for mode,field in enumerate(('no_read_mm2','read_mm2')):
            raw = groups[r['case'],r['task'],r['seed'],str(mode)]
            assert len(raw)==17
            np.testing.assert_allclose(max(raw),float(r[field]),atol=1e-8,rtol=1e-12)
    fig,ax=plt.subplots(figsize=(3.42,2.32))
    fig.subplots_adjust(left=.29,right=.965,top=.86,bottom=.20)
    for j,(case,label) in enumerate(cases):
        vals=[]
        for mode in ('0','1'):
            worst=[max(data)**.5 for (c,t,se,m),data in groups.items() if c==case and m==mode]
            assert len(worst)==4
            np.testing.assert_allclose(worst, worst[0],atol=1e-10,rtol=0)
            vals.append(worst[0])
        ax.plot(vals,[j,j],lw=.9,color='#7c888e')
        ax.plot(vals[0],j,ls='none',marker='o',mfc='white',mec=RUST,ms=5.5,label='No read' if j==0 else None)
        ax.plot(vals[1],j,ls='none',marker='s',mfc=BLUE,mec=BLUE,ms=3.2,label='One read' if j==0 else None)
    ax.set(yticks=range(len(cases)),yticklabels=[c[1] for c in cases],xticks=(0,5,10,15,20),xlim=(-1.2,21),ylim=(7.55,-.55))
    ax.set_xlabel('Worst target distance (mm)',fontsize=7.4,labelpad=2)
    ax.grid(axis='x',color='#dde0e2',lw=.45); ax.set_axisbelow(True)
    ax.spines[['left','top','right']].set_visible(False); ax.tick_params(axis='y',length=0,pad=3,labelsize=7.3); ax.tick_params(axis='x',length=2,pad=1.5,labelsize=7.3)
    fig.legend(*ax.get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.57,1.015),ncol=2,frameon=False,fontsize=7.6,handletextpad=.35,columnspacing=1)
    fig.savefig(HERE.parent/"figures/one-step-geometry.pdf",metadata=META)
    plt.close(fig)


def policy():
    rows = records("sawyer-policy-episodes.csv",
                   "a64457df114268df5f457c0d44396436343c54047dc5319e6dd6586568f08d75")
    groups = defaultdict(dict)
    meta = {}
    for r in rows:
        key = (int(r["seed"]), int(r["case"]))
        assert key not in groups[r["method"]]
        lead = int(r["lead"]) if r["lead"] != "" else None
        groups[r["method"]][key] = (int(r["success"]), r["read_tick"] != "", lead, float(r["final_mm"]))
        meta[key] = (int(r["drop"]), int(r["offset"]))
    methods = [("hand", "No read"), ("prediction", "State rule"), ("fixed_matched", "Matched fixed"),
               ("permuted", "Permuted"), ("innovation", "Hand discrepancy"), ("fixed", "Always fixed")]
    contexts = sorted(groups["hand"])
    assert len(rows) == 864 and len(contexts) == 144
    for method, _ in methods:
        assert groups[method].keys() == set(contexts)
    changing = [k for k in contexts if len({groups[m][k][0] for m, _ in methods}) > 1]
    fixed_ctx = [k for k in contexts if k not in changing]
    assert len(changing) == 4 and sum(groups["hand"][k][0] for k in fixed_ctx) == 73 and len(fixed_ctx) == 140
    flip_labels = {k: chr(65 + i) for i, k in enumerate(changing)}

    fig = plt.figure(figsize=(3.42, 3.05))
    # Top panel (a): Query timing vs. trajectory shift across all dropped-command queries.
    ax_top = fig.add_axes([0.145, 0.56, 0.835, 0.365])
    # Shaded 5-step active drop burst: leads 19..15 -> steps -19..-15 relative to demo contact.
    ax_top.axvspan(-19.5, -14.5, facecolor="#f8ece6", edgecolor="none", zorder=0)
    ax_top.axvline(-14.5, color="#d7a695", lw=0.65, ls="--", zorder=1)
    ax_top.axhline(0, color="#c8d0d3", lw=0.6, zorder=1)
    ax_top.text(-17.0, 152, r"\textbf{Drop burst}", ha="center", va="top", fontsize=6.4, color=RUST)
    ax_top.text(-17.0, 134, r"($-19$ to $-15$)", ha="center", va="top", fontsize=6.0, color="#8a4c3a")

    drop_keys = [k for k in contexts if meta[k][0] == 1]
    assert len(drop_keys) == 72

    # Deterministic small horizontal jitter at lead=-1 for Always fixed so all 72 points are legible.
    fixed_pts = []
    for k in drop_keys:
        succ, queried, lead, fmm = groups["fixed"][k]
        h_succ, _, _, h_fmm = groups["hand"][k]
        assert queried and lead == 1
        delta = abs(fmm - h_fmm)
        fixed_pts.append((k, delta, succ - h_succ))
    # Spread unchanged points lightly around x=-1.0; keep flips centered cleanly.
    rng = np.random.default_rng(7)
    for k, delta, flip in fixed_pts:
        if flip == 0:
            xj = -1.0 + rng.uniform(-0.55, 0.55)
            ax_top.plot(xj, delta, ls="none", marker="o", ms=2.4, mfc="#9aa7ac", mec="#6c7b82", mew=0.35, alpha=0.72, zorder=2)

    # Permuted drop-condition queries (34 in burst at 0 mm, 4 post-burst at leads 4, 2).
    for k in drop_keys:
        succ, queried, lead, fmm = groups["permuted"][k]
        if queried:
            delta = abs(fmm - groups["hand"][k][3])
            xj = -lead + (0.28 if lead >= 15 else 0.0)
            ax_top.plot(xj, delta, ls="none", marker="D", ms=3.1, mfc="white", mec="#4c5d63", mew=0.75, zorder=3)

    # State rule (69 at -16, 3 at -15) and Hand discrepancy (72 at -17): all strictly 0.000 mm!
    for mode, x_off, marker, mfc, mec in [
        ("innovation", 0.0, "^", "white", "#5c6c73"),
        ("prediction", 0.0, "s", BLUE, BLUE),
    ]:
        xs = sorted({-groups[mode][k][2] for k in drop_keys if groups[mode][k][1]})
        for x in xs:
            vals = [abs(groups[mode][k][3] - groups["hand"][k][3]) for k in drop_keys if groups[mode][k][1] and -groups[mode][k][2] == x]
            assert max(vals) == 0.0
            ax_top.plot(x + x_off, 0.0, ls="none", marker=marker, ms=4.3, mfc=mfc, mec=mec, mew=0.85, zorder=5)

    # Highlight the 4 outcome-flipping drop episodes (A, B, C, D) at lead = -1.
    label_offsets = {
        "A": (-1.35, 3.0),
        "B": (-1.35, -7.0),
        "C": (-1.35, 6.5),
        "D": (-1.35, 3.0),
    }
    for k, delta, flip in fixed_pts:
        if flip != 0:
            tag = flip_labels[k]
            is_saved = flip == 1
            ax_top.plot(
                -1.0, delta, ls="none",
                marker="o" if is_saved else "x",
                ms=4.8 if is_saved else 5.2,
                mfc=BLUE if is_saved else "none",
                mec=BLUE if is_saved else RUST,
                mew=1.15, zorder=6,
            )
            dx, dy = label_offsets[tag]
            ax_top.text(-1.0 + dx, delta + dy, r"\textbf{" + tag + "}", ha="right", va="center",
                        fontsize=6.5, color=BLUE if is_saved else RUST)

    ax_top.annotate(
        r"State (72) \& hand (72): 0.0 mm",
        xy=(-16.0, 4.5), xytext=(-13.6, 36.0),
        fontsize=6.2, color=INK, ha="left", va="center",
        arrowprops={"arrowstyle": "-|>", "lw": 0.65, "color": "#58686e", "shrinkA": 1, "shrinkB": 2},
    )
    ax_top.annotate(
        "Permuted (4 post-burst)",
        xy=(-4.1, 129.7), xytext=(-13.6, 129.7),
        fontsize=6.1, color="#4c5d63", ha="left", va="center",
        arrowprops={"arrowstyle": "-|>", "lw": 0.6, "color": "#6b7b81", "shrinkA": 1, "shrinkB": 3},
    )
    ax_top.text(-1.55, 157, r"Fixed ($-1$)", ha="right", va="top", fontsize=6.2, color=INK)
    # Compact frameless marker key in the clean mid-upper region.
    from matplotlib.lines import Line2D
    key_handles = [
        Line2D([], [], ls="none", marker="s", ms=3.5, mfc=BLUE, mec=BLUE, label="State"),
        Line2D([], [], ls="none", marker="^", ms=3.5, mfc="white", mec="#5c6c73", mew=0.75, label="Hand"),
        Line2D([], [], ls="none", marker="D", ms=2.9, mfc="white", mec="#4c5d63", mew=0.7, label="Perm."),
        Line2D([], [], ls="none", marker="o", ms=3.2, mfc=BLUE, mec=BLUE, label="Saved"),
        Line2D([], [], ls="none", marker="x", ms=3.6, mec=RUST, mew=1.0, label="Broken"),
    ]
    ax_top.legend(
        handles=key_handles, loc="upper center", bbox_to_anchor=(0.45, 0.72),
        ncol=2, frameon=False, fontsize=5.85, handletextpad=0.22, columnspacing=0.65, labelspacing=0.25,
    )
    ax_top.set_xlim(-19.8, 0.3)
    ax_top.set_ylim(-12, 165)
    ax_top.set_xticks([-19, -15, -10, -5, -1])
    ax_top.set_yticks([0, 50, 100, 150])
    ax_top.set_xlabel("Query step relative to demonstrated contact", fontsize=6.8, labelpad=1.6)
    ax_top.set_ylabel(r"$|\Delta\,\mathrm{final\ dist.}|$ (mm)", fontsize=6.8, labelpad=1.5)
    ax_top.set_title(r"\textbf{(a) Drop-condition queries ($n=72$/policy): timing vs.\ shift}",
                     fontsize=7.15, pad=3.5, loc="left", color=INK)
    ax_top.spines[["top", "right"]].set_visible(False)
    ax_top.grid(axis="y", color="#e1e5e7", lw=0.45)
    ax_top.set_axisbelow(True)
    ax_top.tick_params(labelsize=6.5, length=2, pad=1.2)

    # Bottom panel (b): Compact 6-policy outcome table on disputed conditions A-D.
    ax = fig.add_axes([0.03, 0.02, 0.94, 0.39])
    ax.set_xlim(0, 100)
    ax.set_ylim(75, 0)
    ax.axis("off")

    def text(x, y, t, align="left", bold=False, size=7.1):
        ax.text(x, y, r"\textbf{" + t + "}" if bold else t, fontsize=size, ha=align, va="center", color=INK)

    text(0, 4, "(b) Disputed outcomes (all 6 policies: 75/144)", bold=True, size=7.15)
    text(0, 15, "Policy", size=6.9)
    text(43, 15, "Reads", "center", size=6.9)
    text(78, 15, "Disputed conditions", "center", size=6.9)
    for j, key in enumerate(changing):
        text(61 + 11.2 * j, 22.5, chr(65 + j), "center", size=6.8)
    ax.plot([0, 99], [26.8, 26.8], color=GRAY, lw=0.6)
    for j, (mode, name) in enumerate(methods):
        y = 33.5 + j * 7.6
        text(0, y, name, size=6.9)
        text(43, y, str(sum(v[1] for v in groups[mode].values())), "center", size=6.9)
        for i, k in enumerate(changing):
            success = groups[mode][k][0]
            ax.plot(
                61 + i * 11.2, y,
                marker="o" if success else "x", ms=4.2,
                mec=BLUE if success else RUST,
                mfc=BLUE if success else "none",
                mew=0.95,
            )
    fig.savefig(HERE.parent / "figures/heldout-read-policy.pdf", metadata=META)
    plt.close(fig)


if __name__=="__main__":
    with mpl.rc_context({"text.usetex":True,"font.family":"sans-serif",
                         "font.sans-serif":["Helvetica"],"axes.linewidth":.55}):
        geometry()
        policy()
