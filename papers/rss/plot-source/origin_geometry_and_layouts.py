"""Draw Fig. 1 from bounded-write geometry and the released 240 Panda samples."""
import argparse
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, Rectangle
from PIL import Image
import hashlib
import json

HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 251.07, 277
INK, GRAY, RULE = '#182c32', '#48595d', '#b6c1c0'
TEAL, RUST = '#007d76', '#c13c13'
SCALE = LinearSegmentedColormap.from_list('separation', ['#fff7c4', '#badf9d', '#55bfac', '#2691b2', '#4355a7', '#30244e'])
ZH = {
    'A   How does the origin change a write?':'A   回读原点怎样改变写入？',
    'B   How far do the paired replays diverge?':'B   两条回放分支相距多远？',
    'Eight layouts per phase, one read at step zero.':'每个阶段八个布局，第零步回读一次。',
    'Panda grasp':'Panda 抓取', 'Schematic':'示意图', 'Without read':'无回读', 'After read':'回读后',
    'A   Which origin sets the next displacement?':'A   下一次位移依据哪个原点？',
    'Same demonstration, observed hand and desired target':'相同示教、实测末端位置与期望目标',
    'Estimated':'估计原点', 'Stored':'已存原点', 'Desired':'期望目标',
    'One axis, two action limits':'单轴示意：两种位移限幅', 'Interior':'未饱和', 'Saturated':'已饱和',
    'Write without read':'无回读写入', 'Write after read':'回读后写入',
    'B   Paired differences across Panda layouts':'B   Panda 各布局的配对差值',
    'Each row follows one layout at 20 Hz.':'每行表示一个布局，控制频率为 20 Hz。',
    'Descent':'下降', 'Lift':'抬升','Target':'写入','write':'目标','Hand':'末端',
    'Control steps from read':'相对回读时刻的控制步','Separation (mm)':'分支间距（mm）'
}

def draw(path, language, tex):
    rows = np.genfromtxt(HERE/'panda-read-trajectories.csv', delimiter=',', names=True, encoding='utf8', dtype=None)
    layouts = np.unique(rows['seed'])
    assert len(layouts) == 8 and len(rows) == 240
    steps = np.arange(-2, 13)
    figure = plt.figure(figsize=(WIDTH/72, HEIGHT/72))
    base = figure.add_axes([0, 0, 1, 1]); base.set(xlim=(0, WIDTH), ylim=(HEIGHT, 0)); base.axis('off')
    def sub(x,y,w,h): return figure.add_axes([x/WIDTH, (HEIGHT-y-h)/HEIGHT, w/WIDTH, h/HEIGHT])
    def text(x, y, label, size=7.6, bold=False, color=INK, ha='left'):
        if language == 'zh': label = ZH.get(label, label)
        if tex and bold: label = r'\textbf{' + label + '}'
        base.text(x, y, label, fontsize=size, weight='bold' if bold else 'normal', color=color, ha=ha, va='center')
    def line(points, color=RULE, width=.7):
        x,y=zip(*points); base.plot(x,y,color=color,lw=width,solid_capstyle='round')
    def dot(x,y,marker,color=INK,open_mark=False,size=4):
        base.plot(x,y,marker,ms=size,mec=color,mfc='white' if open_mark else color,mew=.9)
    ZH.update({'Bounded target write':'有界目标写入', 'Origin estimate':'估计原点',
               'Stored':'存储原点','Desired':'期望位置','Without read':'无回读','After read':'回读后',
               'Panda replay at the read step':'Panda 回读时的回放状态','steps':'步',
               'step 40':'第 40 步','step 85':'第 85 步','Between branches':'配对分支间距',
               'Target':'写入目标','Hand':'末端位置','Read step = 0':'回读步 = 0','Eight layouts':'八个布局',
               'Separation (mm)':'间距（mm）','Steps from read':'相对回读步'})
    def header(y, panel, title):
        color = '#7345ab' if panel == 'A' else '#165865'
        base.add_patch(Rectangle((2,y-7),247,14,facecolor=color,edgecolor='none'))
        base.add_patch(Rectangle((5,y-5.1),10.2,10.2,facecolor='white',edgecolor='none'))
        text(10,y,panel,7.9,True,color,'center')
        text(19,y,title,8.7,True,'white')
    def arrow(start,y,end,color,style):
        base.add_patch(FancyArrowPatch((start,y),(end,y),arrowstyle='-|>',mutation_scale=5,
                       linewidth=.9,linestyle=style,color=color,shrinkA=0,shrinkB=0))
    base.add_patch(Rectangle((2,3),247,76,facecolor='#eee5fa',edgecolor='#bda6d7',linewidth=.5))
    header(8,'A','Bounded target write')
    # Identical true origin and desired endpoint in both schematic examples.
    # Smaller displacement limit changes only the prior/read commands.
    est,stored,desired=91,123,177
    line([(72,33),(238,33)],RULE,.55)
    for x,marker,name in [(est,'o','Origin estimate'),(stored,'s','Stored'),(desired,'D','Desired')]:
        dot(x,33,marker,GRAY if name=='Origin estimate' else INK,open_mark=marker=='o',size=3.9)
        text(x-4 if marker=='o' else x+3 if marker=='s' else x,23,name,7.0,ha='center')
    base.plot([stored,stored],[37,63],color=RULE,lw=.5,ls=':')
    for y,name,limit in [(44,'Interior',90),(61,'Saturated',29)]:
        base.add_patch(Rectangle((5,y-5),48,10,facecolor='#d8bfef',edgecolor='none'))
        text(8,y,name,7.3,True,'#462274')
        for delta,offset,c,ls,mark in [(desired-est,-2.3,RUST,(0,(2.5,1.5)),'s'),(desired-stored,2.3,TEAL,'-','o')]:
            endpoint=stored+min(limit,delta);arrow(stored+.3,y+offset,endpoint-2.2,c,ls);dot(endpoint,y+offset,mark,c,mark=='s',3.8)
    for x,lab,mark,c in [(66,'Without read','s',RUST),(153,'After read','o',TEAL)]:
        base.add_patch(Rectangle((x-3,67.3),74,11,facecolor='white',edgecolor='#c6b3da',linewidth=.4))
        line([(x,73),(x+10,73)],c,.7);dot(x+10,73,mark,c,mark=='s',3.8);text(x+15,73,lab,7.2)
    header(90,'B','Panda replay at the read step')
    text(246,90,'Eight layouts',7.2,color='white',ha='right')
    sources=json.loads((HERE/'panda-read-views.json').read_text(encoding='utf-8'))['frames']
    for x,phase,label in [(48,'descend','Descent'),(151,'raise','Lift')]:
        frame=sources[phase]; image_path=HERE/frame['filename']; assert hashlib.sha256(image_path.read_bytes()).hexdigest()==frame['sha256']
        band, pale, medium = ('#225ab1','#e1edff','#bbd6ff') if phase=='descend' else ('#b64825','#fff0e4','#ffd3b6')
        base.add_patch(Rectangle((x-1,99),95,144,facecolor=pale,edgecolor=medium,linewidth=.6))
        base.add_patch(Rectangle((x-1,99),95,12,facecolor=band,edgecolor='none'))
        text(x+2,105,label,8,True,'white');text(x+90,105,'step '+str(frame['step']),7,color='white',ha='right')
        # All views are cropped with one rectangle so the changing hand/cube relationship is visible.
        ax=sub(x,112,93,57); ax.imshow(np.asarray(Image.open(image_path).crop((79,100,666,460))),interpolation='none');ax.set_axis_off();ax.set_aspect('auto')
        sample=rows[(rows['phase']==phase)&(rows['step_from_read']==0)];err=sample['origin_error_at_read_mm'].mean()
        base.add_patch(Rectangle((x,170),93,12,facecolor=medium,edgecolor='none'))
        text(x+46.5,176,f'{err:.2f} mm 原点误差' if language=='zh' else f'{err:.2f} mm origin error',7.2,ha='center')
        for y,signal in [(186,'write'),(211,'hand')]:
            values=[]
            for layout in layouts:
                run=np.sort(rows[(rows['seed']==layout)&(rows['phase']==phase)],order='step_from_read')
                np.testing.assert_array_equal(run['step_from_read'],steps);values.append(run[signal+'_difference_mm'])
            values=np.array(values);assert np.all((0<=values)&(values<=60));ax=sub(x,y,93,20);ax.pcolormesh(np.arange(-2.5,13.5),np.arange(.5,9.5),values,cmap=SCALE,vmin=0,vmax=60,shading='flat',linewidth=0)
            ax.set_ylim(8.5,.5);ax.axvline(-.5,color='#47254a',lw=.9,ls=':');ax.hlines(np.arange(1.5,8.5),-2.5,12.5,color='#9caeaa',lw=.2,alpha=.6);ax.spines[:].set_visible(False);ax.set_yticks([]);ax.set_xticks([0,4,8,12] if signal=='hand' else []);ax.tick_params(length=2,pad=2)
    text(5,196,'Target',7.6,True,'#165865');text(5,221,'Hand',7.6,True,'#165865')
    text(144,248,'Steps from read',7.3,ha='center');text(4,260,'Separation (mm)',7.3)
    ax=sub(79,257,160,5);ax.imshow(np.linspace(0,60,256)[None,:],aspect='auto',extent=(0,60,0,1),cmap=SCALE);ax.set_yticks([]);ax.set_xticks([0,30,60]);ax.tick_params(length=2,pad=1);ax.spines[:].set_visible(False)
    meta={'CreationDate':None,'ModDate':None,'Creator':'Matplotlib'} if path.suffix=='.pdf' else {'Date':None,'Creator':'Matplotlib'}
    figure.savefig(path,metadata=meta,facecolor='white');plt.close(figure)

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--language',choices=['en','zh'],default='en');parser.add_argument('--output',type=Path,default=HERE.parent/'figures'/'origin-geometry-and-panda-layouts');args=parser.parse_args();args.output.parent.mkdir(parents=True,exist_ok=True)
    settings={'svg.fonttype':'none','svg.hashsalt':'rss-figure-1-ac','pdf.fonttype':42,'font.size':7.5,'xtick.labelsize':7.2,'ytick.labelsize':7.2,'axes.linewidth':.55,'xtick.color':GRAY,'ytick.color':GRAY,'text.color':INK}
    if args.language=='zh':
        import subprocess
        from matplotlib import font_manager
        face=Path(subprocess.check_output(['kpsewhich','FandolHei-Regular.otf'],text=True).strip());font_manager.fontManager.addfont(str(face));settings['font.family']=font_manager.FontProperties(fname=str(face)).get_name();settings['axes.unicode_minus']=False
    for suffix in ['.svg','.pdf']:
        use_tex=suffix=='.pdf' and args.language=='en'
        with mpl.rc_context({**settings,**({'font.family':'sans-serif','font.sans-serif':['Helvetica'],'text.usetex':True} if use_tex else {})}):
            draw(args.output.with_suffix(suffix),args.language,use_tex)
