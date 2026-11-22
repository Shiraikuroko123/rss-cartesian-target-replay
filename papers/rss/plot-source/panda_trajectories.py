"""Plot acquisition-time differences in measured Panda replays."""
import argparse
import csv
import gzip
import json
from pathlib import Path

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

HERE = Path(__file__).resolve().parent
CASES = [('descend', 40, 'Descent'), ('raise', 85, 'Lift')]
WINDOW = np.arange(-2,13)
FIELDS = ['seed','phase','step_from_read','origin_error_at_read_mm','write_difference_mm','hand_difference_mm']

def extract(directory):
    rows = []
    for file in sorted(directory.glob('desired-*.json.gz')):
        runs = json.loads(gzip.decompress(file.read_bytes()))
        for case,tick,_ in CASES:
            u,r = runs[case+'/observer'],runs[case+'/observer_read']
            a,b = u['trace'],r['trace']
            assert u['read_state'] == r['read_state'] and r['paid'] == [tick] and not u['paid']
            for field in ('hand','written','issued','origin','cube'):
                np.testing.assert_array_equal(a[field][:tick],b[field][:tick])
            np.testing.assert_array_equal(a['origin'][tick],b['origin'][tick])
            assert a['success'][-1] == b['success'][-1] == 1
            if case=='raise': assert a['issued'][tick][2] == b['issued'][tick][2] == 1
            err=1000*np.linalg.norm(np.subtract(a['origin_estimate'][tick],a['origin'][tick]))
            writes=1000*np.linalg.norm(np.subtract(a['written'],b['written']),axis=1)
            hands=1000*np.linalg.norm(np.subtract(a['hand'],b['hand']),axis=1)
            rows.extend((u['seed'],case,int(j),err,writes[tick+j],hands[tick+j]) for j in WINDOW)
    assert len(rows)==240
    with (HERE/'panda-read-trajectories.csv').open('w',newline='',encoding='ascii') as f:
        writer=csv.writer(f,lineterminator='\n'); writer.writerow(FIELDS); writer.writerows(rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract', nargs='?', const='', metavar='TRACE_DIRECTORY', help='refresh the CSV from original Panda traces')
    source = parser.parse_args().extract
    if source is not None:
        directory = Path(source) if source else next((parent / 'reports/ral-readback-next-20261120/panda-task/traces'
            for parent in HERE.parents if (parent / 'reports/ral-readback-next-20261120/panda-task/traces').is_dir()), None)
        if directory is None or not directory.is_dir():
            parser.error('Pass the original Panda trace directory to --extract.')
        extract(directory)
    with (HERE/'panda-read-trajectories.csv').open(encoding='ascii') as f: rows=list(csv.DictReader(f))
    seeds=sorted({r['seed'] for r in rows}); assert len(seeds)==8
    fig,axes=plt.subplots(1,2,figsize=(3.45,2.22),sharey=True)
    fig.subplots_adjust(left=.143,right=.98,wspace=.20,bottom=.23,top=.68)
    for ax,(case,tick,title) in zip(axes,CASES):
        series = [[r for r in rows if r['seed']==s and r['phase']==case] for s in seeds]
        for run in series: np.testing.assert_array_equal([int(r['step_from_read']) for r in run],WINDOW)
        ax.axvline(0,ls=':',color='#525b5e',lw=.7)
        for field,color,ls in [('write_difference_mm','#006080','-'),('hand_difference_mm','#ad4825','--')]:
            data=np.array([[float(r[field]) for r in run] for run in series]); np.testing.assert_array_equal(data[:,:2],0)
            for trace in data: ax.plot(WINDOW,trace,color=color,ls=ls,lw=.45,alpha=.48)
            ax.plot(WINDOW,data.mean(axis=0),color=color,ls=ls,lw=1.5)
        errs=[float(run[2]['origin_error_at_read_mm']) for run in series]
        ax.set_title(r'\textbf{'+title+r'}'+'\n'+f'{np.mean(errs):.2f} mm origin error',fontsize=7.25,pad=3.7)
        ax.set(xlim=(-2,12),ylim=(-2,65),xticks=[0,4,8,12],yticks=[0,20,40,60]); ax.spines[['top','right']].set_visible(False)
        ax.tick_params(length=2,labelsize=7,pad=1.7); ax.grid(axis='y',lw=.4,color='#dbe0e1')
    axes[0].set_ylabel('Read / no-read distance (mm)',fontsize=7.4,labelpad=1.8)
    fig.text(.56,.07,'Steps from read',ha='center',fontsize=7.6)
    fig.legend(handles=[Line2D([],[],color='#006080',lw=1.5,label='Target write'),Line2D([],[],color='#ad4825',ls='--',lw=1.5,label='Hand')],loc='upper center',bbox_to_anchor=(.55,1.02),ncol=2,frameon=False,fontsize=7.5,handlelength=1.7)
    fig.savefig(HERE.parent/'figures/origin-readback.pdf',metadata={'CreationDate':None,'ModDate':None,'Creator':'Matplotlib'}); plt.close(fig)

if __name__=='__main__':
    with mpl.rc_context({'text.usetex':True,'font.family':'sans-serif','font.sans-serif':['Helvetica'],'axes.linewidth':.55}): main()
