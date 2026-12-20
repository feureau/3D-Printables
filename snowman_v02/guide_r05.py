"""Full scale, glue side up. Flip left to right from the raised face."""
from build_snowman_r05 import *
from shapely import Point
data=json.loads((out/'validation.json').read_text())
fig=new_figure((210/25.4,297/25.4))
fig.set_layout_engine(None)
ax=fig.add_axes([0,0,1,1])
ax.set(xlim=(0,210),ylim=(0,297),aspect='equal')
ax.axis('off')
ink='#19364a'
def label(x,y,t,size=10):
    ax.text(x,y,t,fontsize=size,color=ink,va='center')
label(15,278,'Snowman R05 65 mm   /   Handle placement',18)
label(15,266,'Print at actual size on A4. Check the 50 mm line before using the outlines.')
label(15,258,'Place the flat backs up, with the hat and head at the top and scarf tail on the right.')
for i,(n,row) in enumerate(data.items()):
    mesh=trimesh.load_mesh(out/f'{i*3+2:02}_{n}_embosser.stl')
    b=section(mesh,1)
    x,y=row['centre']
    x0,y0,X,Y=b.bounds
    mid=[207,148,100][i]
    dx=46+(X+x0)/2
    dy=mid-(Y+y0)/2
    def center(p): return affinity.translate(affinity.scale(p,-1,1,origin=(0,0)),dx,dy)
    paint_region(ax,affinity.scale(center(b),-1,1,origin=(0,0)),'#e2edf0')
    ax.plot(*center(b).exterior.xy,color=ink,lw=.6)
    r=row['foot_radius']
    ax.plot(*center(Point(x,y).buffer(r,quad_segs=60)).exterior.xy,color='#b94128',lw=.8)
    ax.plot(dx-x,dy+y,'+',color='#b94128')
    label(83,mid+8,['01   Body','02   Hat','03   Scarf'][i],14)
    label(83,mid,f'Foot diameter {2*r:g} mm')
    label(83,mid-8,f'Centre {X-x:.2f} mm from left and {Y-y:.2f} mm from top')
label(15,62,'Measure from the outermost edges of the backing. The circle marks the glue footprint.')
label(15,54,'Check each handle through its cutter before bonding. Keep glue inside the circle.')
ax.plot([15,65],[33,33],color=ink,lw=1)
for x in (15,65): ax.plot([x,x],[31,35],color=ink,lw=1)
label(70,33,'50 mm')
fig.savefig(out/'handle-guide.pdf')
fig.savefig(out/'handle-guide.png',dpi=100)

