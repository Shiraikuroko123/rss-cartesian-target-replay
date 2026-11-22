"""Draw the paired controller intervention on a common tabletop (Fig. 1A)."""
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, PathPatch, Polygon
from matplotlib.path import Path as MplPath

HERE = Path(__file__).resolve().parent
INK = '#20343c'
TEAL = '#087d80'
OCHRE = '#aa5231'
STEEL = '#637a80'
RULE = '#b7c4c1'
WHITE = '#ffffff'


def rows(name):
    with (HERE / name).open(encoding='ascii', newline='') as source:
        return list(csv.DictReader(source))


def draw():
    probes = rows('sawyer-native-writes.csv')
    pushes = rows('read-contact-pairs.csv')
    policies = rows('sawyer-policy-episodes.csv')
    totals = (len({r['case'] for r in probes}), len(pushes), len({r['seed'] for r in policies}))
    assert totals == (8, 216, 24)
    width, height = 249, 112
    fig = plt.figure(figsize=(width / 72, height / 72))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, width), ylim=(height, 0))
    ax.axis('off')

    def text(x, y, value, size=7.2, *, bold=False, color=INK, align='left'):
        if bold:
            value = r'\textbf{' + value + '}'
        return ax.text(x, y, value, fontsize=size, va='center', ha=align, color=color, zorder=15)

    def line(points, color=INK, width=.7, **kw):
        x, y = zip(*points)
        return ax.plot(x, y, color=color, lw=width, solid_capstyle='round', solid_joinstyle='round', **kw)

    def poly(points, fill, edge='none', lw=.65, layer=2):
        ax.add_patch(Polygon(points, closed=True, facecolor=fill, edgecolor=edge,
                             linewidth=lw, joinstyle='round', zorder=layer))

    def ellipse(x, y, w, h, fill, edge=INK, lw=.7, layer=4, **kw):
        ax.add_patch(Ellipse((x,y), w, h, edgecolor=edge, facecolor=fill,
                             linewidth=lw, zorder=layer, **kw))

    def pivot(x, y, r):
        ax.add_patch(Circle((x, y), r, facecolor='#d4e0df', edgecolor=INK, linewidth=.8, zorder=7))
        ax.add_patch(Circle((x, y), .42*r, facecolor=INK, edgecolor='none', zorder=8))

    def arrow(start, end, color, *, dashed=False, size=4.8, width=.85, layer=6):
        ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=size,linewidth=width,
                                    color=color,shrinkA=0,shrinkB=0,
                                    linestyle=(0,(2.8,2.2)) if dashed else '-',zorder=layer))

    def curve(points, color, width=.8, style='-', layer=3):
        path=MplPath(points,[MplPath.MOVETO]+[MplPath.CURVE4]*(len(points)-1))
        ax.add_patch(PathPatch(path, fill=False, edgecolor=color, linewidth=width,
                               linestyle=style, capstyle='round', zorder=layer))

    text(1, 5, 'A', 8.1, bold=True)
    text(12, 5, 'Paired replay', 8.8, bold=True)

    # Axonometric work surface connects the observation, target setter, and scoring view.
    poly([(3,53),(181,30),(246,49),(67,75)], '#f0f4f2', layer=0)
    poly([(3,53),(67,75),(246,49),(246,50.7),(67,76.7),(3,54.7)], '#d8e2df', layer=0)
    # The jointed robot is a schematic, not a model- or seed-specific render.
    ellipse(27,57.5,24,5,'#d3ddda','none',layer=1)
    poly([(14,53),(32,51.3),(32,56.1),(14,58.2)], '#b2c3c5', INK, layer=3)
    ellipse(23,53,18,5.5,'#e5edec',layer=4)
    poly([(17,51.4),(20.5,38.7),(25.7,38.3),(28.2,51.1)], '#d2dfde', INK, layer=4)
    # Dark narrow edges preserve joint articulation when printed in grayscale.
    poly([(19,39),(22,17.8),(26.2,15.6),(28.7,18),(25.5,40.7)], '#cfdddc', INK, layer=5)
    poly([(24.3,17.2),(28.3,16.2),(49.8,26),(54.2,30.4),(49.8,32.8),(45.9,29.6),(25,21.5)], '#e5eeec', INK, layer=5)
    poly([(49.7,27.1),(53,28.1),(58.3,40.6),(55,42),(50.2,32.3)], '#b6cccc', INK, layer=5)
    pivot(22.6,39.6,4.7); pivot(25,18.5,3.9); pivot(51.1,29.7,3.4)
    poly([(54.7,40.1),(58.7,38.8),(61,42.4),(56.5,44.3)], INK, layer=7)
    line([(56.8,43.2),(56.5,47.5),(60.2,49.6)], INK,1.25,zorder=6)
    line([(60.2,41.7),(63.4,43.7),(63.5,47.8)], INK,1.25,zorder=6)
    # Short dotted path is the source demonstration history behind the live hand.
    curve([(32,59),(42,58),(46,51),(60.7,49.3)],STEEL,.95,(0,(2,2)))

    # Two pre-action information states feed the same bounded setter.
    # They are branches in the task diagram, not different camera coordinates.
    line([(65,47.9),(77,45.9),(85,35.3),(97,33.7)],OCHRE,.95,ls=(0,(2.3,1.7)))
    line([(77,45.9),(87,50.7),(101,48.9)],TEAL,1.1)
    ax.add_patch(Circle((98.4,33.4),2.25,facecolor=WHITE,edgecolor=OCHRE,lw=1,zorder=7))
    ax.add_patch(Circle((102.5,48.6),2.15,facecolor=TEAL,edgecolor=TEAL,lw=.7,zorder=7))
    text(90,22.5,'Inferred origin',7.2,color=OCHRE)
    text(80.8,61.2,'Read-back origin',7.2,color=TEAL)
    line([(101.2,33.1),(114,31.4),(123,38.5)],OCHRE,.95,ls=(0,(2.3,1.7)))
    line([(105,48.3),(119,46.5),(123,38.5)],TEAL,1.1)
    arrow((123,38.5),(133.1,37.2),INK)
    # Feasible target set and installed target. The cross is the unconstrained request.
    poly([(135,35),(150.8,32.8),(159.6,37.5),(143.4,39.8)],'#c8e4de',TEAL,.7,layer=4)
    arrow((141.8,37.2),(154.8,35.1),TEAL,width=1.1,layer=7)
    ax.plot(154.8,35.1,marker='s',ms=3.2,mec=TEAL,mfc=TEAL,zorder=8)
    line([(156.6,34.8),(161.9,33.9)],TEAL,.7,ls=(0,(1.1,1.3)),zorder=7)
    ax.plot(163.5,33.6,marker='+',ms=4.5,mew=.8,color=INK,zorder=8)
    text(146,22.5,'Bounded write',7.2)

    # Shared, post-command physical readout: contact and final object position.
    arrow((165.8,38.5),(173.7,40.2),STEEL,width=.8)
    line([(176.6,38.9),(182.2,40.3),(183.5,43)],INK,1.2,zorder=5)
    line([(176.2,43.7),(182.1,45.1),(184.6,43.7)],INK,1.2,zorder=5)
    ellipse(189,46.5,13,4,'#c4d5d1','none',layer=2)
    poly([(182.9,39.8),(194.8,39.3),(194.8,44.6),(182.9,45.1)],'#95b9b6',INK,.7,layer=4)
    ellipse(188.9,44.7,11.9,4.2,'#95b9b6',INK,.65,layer=4)
    poly([(183.2,39.8),(194.5,39.4),(194.5,44.4),(183.2,44.9)],'#95b9b6',layer=5)
    ellipse(188.9,39.8,12,4.6,'#d7e9e3',INK,.65,layer=6)
    curve([(197,43),(208,43.7),(213,48),(220.2,49)],STEEL,.85,(0,(1.6,2.0)))
    ellipse(226,49.8,11.7,4.5,'none',STEEL,.8,layer=4,linestyle=(0,(2.1,1.8)))
    text(200,68,'Contact / outcome',7.2,align='center')
    text(2,72.6,'Tape + hand',7.2,bold=True)
    text(2,81.5,'Sent commands',7.0)
    # Figure references attach the experimental census to its role in the paper.
    line([(1,88.5),(248,88.5)],RULE,.55)
    text(2,96,'One-step bound',7.1,bold=True); text(80,96,'Push outcomes',7.1,bold=True); text(164,96,'Read timing',7.1,bold=True)
    text(2,106,f'{totals[0]} geometries (Fig. 2)',7.1)
    text(80,106,f'{totals[1]} pairs (Fig. 3)',7.1)
    text(164,106,f'{totals[2]} layouts (Fig. 4)',7.1)
    fig.savefig(HERE.parent/'figures/study-workflow.pdf',metadata={'Creator':'Matplotlib','CreationDate':None,'ModDate':None})
    plt.close(fig)


if __name__ == '__main__':
    with mpl.rc_context({'text.usetex':True,'font.family':'sans-serif','font.sans-serif':['Helvetica']}):
        draw()
