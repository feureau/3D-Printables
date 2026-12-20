from build_r01 import *
from render import orthographic
import trimesh,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.plotting import plot_polygon
from shapely import LineString
fig,axes=plt.subplots(1,3,figsize=(10,5))
for ax,title in zip(axes,['Dough transfer','Pocket stamp','Finishing stamp']):
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title(title)
def draw(i,p,c):
    plot_polygon(p,ax=axes[i],add_points=False,facecolor=c,edgecolor='none')
draw(0,cuts[0],'#edb45f')
for p in cuts[1:]: draw(0,p,'#bc3931')
for i,rows in enumerate([main,finish],1):
    draw(i,plate,'#215467')
    for t,f,z,h,*_ in rows:
        draw(i,f,'#468ca0')
        draw(i,t,'#bbe6de' if h==1 else '#f5b367')
        if h==1: draw(0,t,'#995325' if i==1 else '#7d1e21')
axes[0].invert_xaxis()
fig.tight_layout()
fig.savefig(out/'preview.png',dpi=165)
fig,axes=plt.subplots(2,1,figsize=(11,5))
for ax,rows,level,title in zip(axes,[main,finish],[5.3,5.6],['First press   /   0.7 mm grooves and 1.5 mm pockets','Second press   /   0.4 mm grooves in flush red inserts']):
    def band(p,a,b,color):
        for g in [p.intersection(LineString([(16,-46),(16,1)]))]:
            for l in getattr(g,'geoms',[g]):
                if not l.is_empty: ax.fill_between([-l.bounds[3],-l.bounds[1]],a,b,color=color)
    band(cuts[0],0,5,'#edb45f')
    if level>5.4:
        for p in cuts[1:]: band(p,3.5,5,'#bc3931')
    band(plate,level,level+3,'#215467')
    for t,f,z,h,*_ in rows: band(t,level-h,level,'#468ca0')
    ax.set_title(title,loc='left')
    ax.set_ylabel('Height (mm)')
    ax.set_xlim(-1,46)
    ax.set_ylim(0,9)
axes[1].set_xlabel('Centreline from hat to boots (mm)   /   root bevels omitted')
fig.tight_layout()
fig.savefig(out/'section.png',dpi=160)
meshes=[]
for i,n in enumerate(names):
    m=trimesh.load_mesh(out/(n+'.stl'))
    m.apply_translation(-m.bounds.mean(axis=0))
    m.apply_translation(((i%4)*44,-(i//4)*58,m.extents[2]/2))
    meshes.append(m)
orthographic(meshes,['#62b4bc','#e2a564','#e2a564','#62b4bc','#62b4bc','#7497ae','#7497ae'],58,-85,2400).save(out/'tools.png')
