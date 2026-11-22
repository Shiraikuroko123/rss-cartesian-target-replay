"""Rebuild the single-column Sawyer contact figure from the adjacent table.

With --source path/to/paired.csv, extract the table from the native paired results.
"""
import argparse
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


HERE = Path(__file__).resolve().parent
TABLE = HERE / "read-contact-pairs.csv"
FIGURE = HERE.parent / "figures/read-contact.pdf"
FIELDS = ("seed", "offset", "lead", "changed_write", "changed_contact", "none_success", "read_success")
INK = "#19262d"
BLUE = "#006080"
RUST = "#a44932"
GRAY = "#e7eced"


def read(path):
    with path.open(encoding="utf8", newline="") as stream:
        rows = [{k: int(row[k]) for k in FIELDS} for row in csv.DictReader(stream)]
    assert len(rows) == len(set((r["seed"], r["offset"], r["lead"]) for r in rows)) == 216
    assert all(r[k] in (0, 1) for r in rows for k in FIELDS[3:])
    assert len({r["seed"] for r in rows}) == 24
    assert {r["offset"] for r in rows} == {-24, 0, 24} and {r["lead"] for r in rows} == {1, 5, 12}
    return rows


def figure(rows):
    fig, ax = plt.subplots(figsize=(3.43, 1.02))
    fig.subplots_adjust(left=.02,right=.98,bottom=.04,top=.97)
    ax.set(xlim=(0,100),ylim=(30,0)); ax.axis('off')
    assert all(r['changed_write'] for r in rows)
    for x,title in [(1,'First contact'),(45,'Saved'),(69,'Unchanged'),(92,'Broken')]:
        ax.text(x,4,title,ha='left' if x==1 else 'center',va='center',size=7.7,color=INK)
    ax.plot([1,99],[8.1,8.1],color='#a3aeb2',lw=.6)
    for j,(c,label) in enumerate([(1,'Changed'),(0,'No change detected')]):
        group=[r for r in rows if r['changed_contact']==c]; y=13.2+j*10.0
        ax.text(1,y,label,ha='left',va='center',fontsize=7.5,color=INK)
        for x,sign,color in [(45,1,BLUE),(69,0,INK),(92,-1,RUST)]:
            n=sum(r['read_success']-r['none_success']==sign for r in group)
            ax.text(x,y,str(n),ha='center',va='center',fontsize=8.4,color=color)
    ax.plot([1,99],[27.9,27.9],color='#a3aeb2',lw=.6)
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
    with mpl.rc_context({"text.usetex": True, "font.family": "sans-serif", "font.sans-serif": ["Helvetica"]}):
        fig = figure(rows)
        fig.savefig(FIGURE, metadata={"Creator": "Matplotlib", "CreationDate": None, "ModDate": None})
        plt.close(fig)
