from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,json
out=Path(__file__).resolve().parent.parent/'donut/releases/02-lipless/45mm'
paths=[np.array(p) for p in json.loads((out/'sections.json').read_text())]
fig,axes=plt.subplots(1,3,figsize=(13,7),facecolor='#faf8f2')
fig.suptitle('DONUT    /    45 mm     +     R02    /    LIPLESS',fontsize=19,weight='bold',color='#193849')
for i,ax in enumerate(axes):
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_xlim(-30,30)
    ax.set_ylim(-4,81)
    lift=18 if i==0 else 0
    def draw(k,tint,offset=0):
        x,z=paths[k].T
        for s in [1,-1]:
            ax.fill(s*x,z+offset,color=tint,ec='#213f48',lw=.6)
    draw(0,'#98bcc4')
    draw(3 if i==2 else 1,'#377088',lift)
    draw(5,'#27526a',10+lift+(6 if not i else 0))
    if i: draw(2*i,'#efb35e')
    ax.plot([-29,29],[0,0],color='#28424c',lw=1)
    ax.set_title(['Assembly','Filled','Blind ring'][i],fontsize=15,color='#193849')
    if i:
        ax.text(0,67,'7 mm target height' if i==1 else '2.5 mm depression',ha='center')
        ax.text(0,61,'Manual depth control',ha='center',color='#377088')
    else:
        ax.text(0,6,'45 mm bore',ha='center')
        ax.annotate('Glue here',xy=(0,28),xytext=(10,42),arrowprops=dict(arrowstyle='->'))
fig.text(.5,.055,'44.1 mm forming head    /    3 mm backing    /    16 mm glue base    /    45 mm handle',ha='center',fontsize=13)
plt.tight_layout(rect=[0,.09,1,.93])
fig.savefig(out/'sections.png',dpi=128)
