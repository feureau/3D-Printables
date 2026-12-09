from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'cookie-tooling'))
from solid import Boundary,cutter
from build import mesh_checks
import build123d as bd
import trimesh,numpy as np,shapely
from shapely import Polygon,LineString,Point
from shapely.affinity import scale,translate
from scipy.ndimage import gaussian_filter,binary_fill_holes
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.tri import Triangulation
from scipy.interpolate import make_interp_spline
out=ROOT/'releases/01-original';out.mkdir(exist_ok=True)
ref=np.asarray(Image.open(ROOT/'inputs/matcha_christmas_tree_pot_cookie.png').convert('RGB')).astype(float)
r,g,b=ref.transpose(2,0,1)
def outline(mask):
    contours=plt.contour(gaussian_filter(binary_fill_holes(mask).astype(float),4),levels=[.5])
    p=max((Polygon(v) for v in contours.allsegs[0] if len(v)>3),key=lambda p:p.area)
    plt.close()
    return p.simplify(1.4)
raw=outline((g-b>40)&(r-b>42))
k=45/(raw.bounds[3]-raw.bounds[1])
def mm(p): return scale(p,k,k,origin=(0,0))
C=mm(raw)
star=mm(outline((r-g>22)&(g-b>55)&(np.indices(r.shape)[0]<395)))
pot=mm(outline((r-g>48)&(np.indices(r.shape)[0]>976)))
# Extend only the exposed boundary; keep the internal colour seam.
def patch(p):
    return p.union(p.buffer(1.1).difference(C.buffer(-.05))).buffer(.06).buffer(-.06)
star,pot=patch(star),patch(pot)
B=C.buffer(-.45); F=C.buffer(3)
features=[]
def curve(points,width,height):
    a=np.array(points); t=np.arange(len(a))
    line=LineString(make_interp_spline(t,a,k=min(2,len(a)-1))(np.linspace(0,t[-1],42)))
    features.append((mm(line).buffer(width/2,quad_segs=6),height))
curve([(390,527),(475,562),(575,540),(695,463),(778,390)],1.45,1.04)
curve([(401,580),(495,642),(650,695),(790,706),(870,669)],1.45,1.04)
curve([(288,829),(340,843),(387,821),(455,860),(513,840),(615,865),(745,814),(864,721)],1.35,.96)
for x,y in [(740,535),(446,708),(834,861)]:
    features.append((mm(Point(x,y)).buffer(2.05,quad_segs=14),1.24))
    curve([(x,y-71),(x,y-48)],.72,.56)
def sparkle(x,y,w):
    pts=[(x+dx*w,y+dy*w) for dx,dy in [(0,-1),(.3,-.3),(1,0),(.3,.3),(0,1),(-.3,.3),(-1,0),(-.3,-.3)]]
    features.append((mm(Polygon(pts)).buffer(.10),-.64))
sparkle(526,452,31);sparkle(614,798,28);sparkle(622,1090,26)
curve([(435,1018),(545,1023),(700,1022),(800,1017)],1.4,.76)
body=Boundary();body.flat(F,0);body.sides(F,0,3);body.flat(F-B,3)
base=13.65
body.sides(B,3,base)
occupied=Polygon(); surfaces=[]
def cap(p,z):
    body.flat(p,z)
    for tri in shapely.constrained_delaunay_triangles(p).geoms:
        surfaces.append([(x,y,z) for x,y in list(tri.exterior.coords)[:3]])
for p,h in features:
    p=p.intersection(B.buffer(-.12)).difference(occupied.buffer(.1)).simplify(.025)
    if p.is_empty:continue
    occupied=occupied.union(p)
    prev=p;z=base
    center=p.representative_point()
    for f in [.78,.53,.3,.12]:
        # Inward parallel rings keep elongated cords at full length.
        radius=shapely.maximum_inscribed_circle(p,tolerance=.04).length
        inner=p.buffer(-radius*(1-f),quad_segs=4).simplify(.015)
        if inner.is_empty or not prev.contains_properly(inner):break
        nz=base+h*np.sqrt(1-f*f)
        high=set(map(tuple,shapely.get_coordinates(inner)))
        for tri in shapely.constrained_delaunay_triangles(prev-inner).geoms:
            face=[(x,y,nz if (x,y) in high else z) for x,y in list(tri.exterior.coords)[:3]]
            body.panel(face);surfaces.append(face)
        prev,z=inner,nz
    cap(prev,z)
cap(B-occupied,base)
stamp=body.finish()
solids=[];report={}
for name,p,h in [('main',C,15),('star',star,10),('pot',pot,10)]:
    s=cutter(p,p.buffer(1.2)-p,dict(height=h,rim_height=3,taper_height=3 if h==15 else 2,edge=.6,wall=1.2,rim_outer_offset_from_opening=3 if h==15 else 2.5),0)
    solids.append((name,s))
solids.insert(1,('embosser',stamp))
package=bd.Mesher();plate=[];x=0
for name,s in solids:
    bd.export_step(s,out/(name+'.step'));bd.export_stl(s,out/(name+'.stl'))
    report[name]=mesh_checks(trimesh.load_mesh(out/(name+'.stl')),s)
    assert bd.import_step(out/(name+'.step')).is_valid
    box=s.bounding_box();part=s.moved(bd.Location((x-box.min.X,-box.min.Y,0)));part.label=name
    plate.append(part);package.add_shape(part);x+=box.size.X+6
package.write(out/'complete_toolset.3mf');bd.export_step(bd.Compound(children=plate),out/'complete_toolset.step')
report.update(guide_clearance_mm=C.boundary.distance(B),stop_contact_mm2=F.difference(C).area,background_height_mm=18-base)
(out/'validation.json').write_text(json.dumps(report,indent=2))
fig,(ax,bx)=plt.subplots(1,2,figsize=(8,5));ax.imshow(ref.astype('uint8'));ax.plot(*raw.exterior.xy,color='white',lw=.5);ax.axis('off');ax.set_title('Reference and cutting outline')
for p,color in [(C,'#8da34f'),(star.intersection(C),'#f4c45c'),(pot.intersection(C),'#c98747')]:bx.fill(*p.exterior.xy,color=color)
from matplotlib.collections import PolyCollection
t=np.asarray(surfaces); normals=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);normals/=np.linalg.norm(normals,axis=1)[:,None];normals*=np.sign(normals[:,2,None])
shade=np.clip(.5+normals@np.array([.45,.45,-.5]),0,1)
bx.add_collection(PolyCollection(t[:,:,:2],facecolors=[(0,0,0,min(.55,v)) for v in shade],linewidth=0,antialiased=False))
bx.set_aspect('equal');bx.invert_yaxis();bx.axis('off');bx.set_title('Predicted dough impression')
fig.savefig(out/'impression.png',dpi=180);plt.close()
m=trimesh.load_mesh(out/'embosser.stl');lines=trimesh.intersections.mesh_plane(m,[0,1,0],[0,535*k,0])
for seg in lines:plt.plot(seg[:,0],18-seg[:,2],color='teal',lw=.8)
plt.axhline(5,ls='--',lw=.6);plt.ylabel('Height above work surface (mm)');plt.xlabel('Section through upper bauble (mm)');plt.axis('equal');plt.savefig(out/'section.png',dpi=150)

import runpy; runpy.run_path(str(ROOT/"preview_tree.py"))


