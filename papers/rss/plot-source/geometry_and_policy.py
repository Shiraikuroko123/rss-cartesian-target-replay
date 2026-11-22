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
    for r in rows:
        key = (int(r["seed"]), int(r["case"]))
        assert key not in groups[r["method"]]
        groups[r["method"]][key] = (int(r["success"]),r["read_tick"]!="")
    methods = [("hand","No read"),("prediction","State rule"),("fixed_matched","Matched fixed"),
               ("permuted","Permuted"),("innovation","Hand discrepancy"),("fixed","Always fixed")]
    assert len(rows)==864 and len(groups["hand"])==144
    methods = [('hand','No read'),('prediction','State rule'),('fixed_matched','Matched fixed'),
               ('permuted','Permuted'),('innovation','Hand discrepancy'),('fixed','Always fixed')]
    contexts = sorted(groups['hand'])
    assert len(rows)==864 and len(contexts)==144
    for method,_ in methods: assert groups[method].keys()==set(contexts)
    changing=[k for k in contexts if len({groups[m][k][0] for m,_ in methods})>1]
    fixed=[k for k in contexts if k not in changing]
    assert len(changing)==4 and sum(groups['hand'][k][0] for k in fixed)==73 and len(fixed)==140
    fig,ax=plt.subplots(figsize=(3.42,1.96))
    ax.set_position([.03,.04,.94,.92]); ax.set_xlim(0,100); ax.set_ylim(70,0); ax.axis('off')
    def text(x,y,t,align='left',bold=False):
        ax.text(x,y,r'\textbf{'+t+'}' if bold else t,fontsize=7.6,ha=align,va='center',color=INK)
    text(0,3,'Policy'); text(42,3,'Reads','center'); text(77,3,'Disputed conditions','center')
    for j,key in enumerate(changing): text(59+11.7*j,11,chr(65+j),'center')
    for j,(mode,name) in enumerate(methods):
        y=20+j*8.5; text(0,y,name); text(42,y,str(sum(v[1] for v in groups[mode].values())),'center')
        for i,k in enumerate(changing):
            success = groups[mode][k][0]
            ax.plot(59+i*11.7,y,marker='o' if success else 'x',ms=4.8,mec=BLUE if success else RUST,mfc=BLUE if success else 'none',mew=1.0)
    ax.plot([0,99],[15,15],color=GRAY,lw=.6)
    fig.savefig(HERE.parent/"figures/heldout-read-policy.pdf",metadata=META)
    plt.close(fig)


if __name__=="__main__":
    with mpl.rc_context({"text.usetex":True,"font.family":"sans-serif",
                         "font.sans-serif":["Helvetica"],"axes.linewidth":.55}):
        geometry()
        policy()
