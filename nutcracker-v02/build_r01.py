from pathlib import Path
import sys,json,xml.etree.ElementTree as ET
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'cookie-tooling'))
from fixture import path_region,NS,polygons
from shapely import Polygon,Point,union_all
from shapely.affinity import translate
out=here/'releases/01-lipless/45mm'
out.mkdir(exist_ok=True,parents=True)
names=['01_body','02_pockets','03_finish','04_hat','05_jacket','06_handle_a','07_handle_b']
svg=ET.parse(next((here/'royal_hussar_v02').glob('*combined.svg')))
def reduce_path(p):
    tol=.004
    q=p.simplify(tol)
    while q.boundary.hausdorff_distance(p.boundary)>=.005:
        tol/=2
        q=p.simplify(tol)
    assert q.is_valid and q.boundary.hausdorff_distance(p.boundary)<.005
    return q
body,plate,natural,hat,jacket,hcut,jcut,plate2,hmark,jmark=[reduce_path(path_region(n)) for n in svg.iter(NS+'path')]
assert plate.equals(plate2)
cuts=[Polygon(x.interiors[0]) for x in (body,hcut,jcut)]
assert plate.contains(Point(16,-22.5).buffer(8))
def gap(p,group):
    return min(p.distance(q) for q in group if q is not p)
def make_rows(features,bosses):
    allparts=features+bosses
    rows=[]
    for p in allparts:
        boss=p in bosses
        # Widen simple dots where space permits. Keep connected outlines intact.
        x,y,X,Y=p.bounds
        dot=p.area>.72*(X-x)*(Y-y) and max(X-x,Y-y)<1.61
        grow=max(0,min((1.6-max(X-x,Y-y))/2,(gap(p,allparts)-.81)/2)) if dot and not boss else 0
        tip=p.buffer(grow).simplify(.002) if grow else p
        run=min(.35,(gap(p,allparts)-.16)/2-grow,tip.distance(plate.boundary)-.05)
        root=tip.buffer(run).simplify(.004)
        assert run>0 and plate.contains(root) and root.contains(tip)
        rows.append((tip,root,.26 if bosses else .55,1.8 if boss else 1.,grow,run))
    return rows
main=make_rows(polygons(natural),[hat,jacket])
finish=make_rows(polygons(hmark)+polygons(jmark),[])
report=dict(guide=plate.distance(cuts[0].boundary),inserts=[])
for a,b in zip(cuts[1:],[hat,jacket]):
    assert b.contains(a)
    report['inserts'].append(a.distance(b.boundary))
for key,rows in [('base',main),('red',finish)]:
    tips,feet=zip(*[(r[0],r[1]) for r in rows])
    report[key]=[dict(bounds=t.bounds,gap=gap(t,tips),root_gap=gap(f,feet),growth=g,run=r,rise=z,height=h) for t,f,z,h,g,r in rows]
    assert min(i['gap'] for i in report[key])>=.8 and min(i['root_gap'] for i in report[key])>.12
    if key=='red': assert all(union_all(cuts[1:]).contains(t) for t in tips)
def build():
    import solid,build123d as bd,trimesh
    from build import mesh_checks
    from build_gingerbread_v2 import build_handle
    from build_gingerbread_r03 import loft_band
    def stamp(rows):
        b=solid.Boundary()
        b.flat(plate,0)
        b.sides(plate,0,3)
        b.flat(plate-union_all([r[1] for r in rows]),3)
        for t,f,z,h,*_ in rows:
            loft_band(b,t,f,3,z,3+h)
            b.flat(t,3+h)
        return b.finish()
    tools=[]
    for i,name in enumerate(names):
        print(name,flush=True)
        if i in [0,3,4]:
            p=cuts[0 if not i else i-2]
            spec=dict(height=10 if i else 15,rim_height=3,taper_height=2 if i else 3,edge=.6,wall=1.2,rim_outer_offset_from_opening=2.5 if i else 3)
            tool=solid.cutter(p,p.buffer(1.2).simplify(.002),spec,0)
        elif i<3: tool=stamp(main if i==1 else finish)
        else: tool=build_handle()
        bd.export_step(tool,out/(name+'.step'))
        bd.export_stl(tool,out/(name+'.stl'))
        check=bd.import_step(out/(name+'.step'))
        assert check.is_valid and len(check.solids())==1
        mesh=trimesh.load_mesh(out/(name+'.stl'))
        report[name]=dict(mesh_checks(mesh,check),size=mesh.extents.tolist())
        tools.append(tool.translate((i*50,0,0)))
        (out/'validation.json').write_text(json.dumps(report,indent=2,default=float))
    bd.export_step(bd.Compound(children=tools),out/'toolset.step')
if __name__=='__main__': build()

