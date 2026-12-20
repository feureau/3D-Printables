import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,json
from pathlib import Path
out=Path(__file__).resolve().parent.parent/'donut/releases/01-original/45mm'
paths=[np.array(p) for p in json.loads((out/'sections.json').read_text())]
fig,axes=plt.subplots(3,2,figsize=(12,10),height_ratios=[1.2,1,.64],facecolor='#faf8f2')
fig.suptitle('DONUT    /    45 mm     +     V01',fontsize=20,weight='bold',color='#193849')
def draw(ax,idx,color,lift=0):
    x,z=paths[idx].T
    for s in [1,-1]:
        ax.fill(s*x,z+lift,color=color,ec='#213f48',lw=.7)
for col,(p,title) in enumerate([(1,'Filled'),(3,'Blind ring')]):
    for row in range(3):
        ax=axes[row,col]
        ax.set_aspect('equal')
        ax.axis('off')
        ax.set_xlim(-30,30)
        ax.set_ylim(-2,[38,23,11][row])
        if row<2:
            draw(ax,0,'#98bcc4')
            draw(ax,p,'#377088',18 if row==0 else 0)
        if row: draw(ax,p+1,'#efb35e')
        ax.plot([-29,29],[0,0],color='#28424c',lw=1)
        ax.set_title([title+'   /   separated by 18 mm','Seated   /   stop at 15 mm',('Flat top   /   37 mm' if not col else '14 mm recess   /   4.5 mm floor')][row],color='#153a46',fontsize=13)
        if row==0:
            ax.text(0,30,'Guide  44.1 mm',ha='center',color='white')
            ax.text(0,6,'Bore  45 mm',ha='center')
        if row==2: ax.text(0,1,'45 mm',ha='center')
fig.text(.5,.025,'Nominal raw dough   /   7 mm high    •    3 mm lower wall    •    45° shoulder    •    0.45 mm radial clearance',ha='center')
plt.tight_layout(rect=[0,.045,1,.96])
fig.savefig(out/'sections.png',dpi=135)
fig=plt.figure(figsize=(12,6),facecolor='#faf8f2')
for n,i in enumerate([2,4]):
    ax=fig.add_subplot(1,2,n+1,projection='3d',facecolor='#faf8f2')
    a=np.linspace(0,2*np.pi,241)
    r,z=paths[i][1:-1].T
    ax.plot_surface(np.outer(r,np.cos(a)),np.outer(r,np.sin(a)),np.outer(z,np.ones_like(a)),color='#efb35e',rstride=1,cstride=1,linewidth=0,antialiased=False)
    ax.set_box_aspect((45,45,7))
    ax.set_axis_off()
    ax.view_init(34,-65)
    ax.set_title(['Filled   /   6.33 mm starting sheet','Blind ring   /   6.15 mm starting sheet'][n],y=.86,color='#193849')
fig.subplots_adjust(0,0,1,1,wspace=0)
fig.savefig(out/'cookie-preview.png',dpi=120)
