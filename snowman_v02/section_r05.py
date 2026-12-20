from build_snowman_r05 import *
from shapely import LineString
mesh=trimesh.load_mesh(out/'02_vanilla_embosser.stl')
body=Polygon(section(trimesh.load_mesh(out/'01_vanilla_cutter.stl'),1).interiors[0])
x=(body.bounds[0]+body.bounds[2])/2
line=LineString([(x,1),(x,-70)])
def intervals(p):
    cut=p.intersection(line)
    for piece in getattr(cut,'geoms',[cut]):
        if not piece.is_empty: yield [-piece.bounds[3],-piece.bounds[1]]
fig=new_figure((10,7))
ax,top=fig.subplots(2,1,gridspec_kw={'height_ratios':[2,1]})
ax.imshow(orthographic([mesh],['#468296'],56,-77,pixels=1900))
ax.axis('off')
ax.set_title('Body stamp   /   two smooth pocket bosses')
def fill(p,b,t,c):
    for xx in intervals(p): top.fill_between(xx,b,t,color=c,linewidth=0)
fill(body,0,5,'#efddbb')
fill(section(mesh,2),7.3,10.3,'#34647b')
fill(section(mesh,5.99),4.3,7.3,'#468296')
fill(section(mesh,6.79),3.5,7.3,'#468296')
for y in (3.5,4.3,5):
    top.axhline(y,ls=':',lw=.6,color='#614431')
top.set_xlim(-1,66)
top.set_ylim(0,11)
top.set_yticks([0,3.5,4.3,5,7.3,10.3])
top.set_ylabel('Height above board (mm)')
top.set_xlabel('Centreline from hat to base (mm)   /   bevels omitted')
top.set_title('Nominal press on 5 mm dough   /   3.5 mm floor under both inserts')
fig.savefig(out/'section.png',dpi=140)
