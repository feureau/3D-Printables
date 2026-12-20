"""Revolve closed radial sections in board coordinates."""
from pathlib import Path
import json, math, re
import xml.etree.ElementTree as ET
import build123d as b
import trimesh
import numpy as np
from shapely.geometry import Polygon
from shapely.affinity import translate

root=Path(__file__).resolve().parent.parent/'donut'
src=root/'donut_v01_codex_handoff/donut_v01_handoff'
out=root/'releases/01-original/45mm'
names=['01_shared_cutter','02_filled_pusher','03_ring_pusher']
ref=json.loads((src/'donut_v01_parameters.json').read_text())
params=ref['parameters']

def profiles(p):
    R=p['outer_diameter']/2
    H=p['cookie_height']
    S=p['vertical_sidewall_height']
    A=R-p['chamfer_radial_run']
    G=R-p['pusher_radial_clearance']
    E=H-(H-S)*(G-A)/(R-A) if R>A else 0
    T=p['cutter_height']
    Z=T+p['stop_flange_thickness']
    B=R+p['body_wall']
    F=B+p['grip_extension_beyond_body']
    D=R+p['edge_wall']
    L=p['external_taper_height']
    U=T-p['grip_rim_height']
    a=p['depression_floor_diameter']/2
    c=p['depression_opening_diameter']/2
    h=H-p['depression_depth']
    if not (0<a<c<A<G<R<D<=B<F and 0<S<H<T<Z and 0<h<H and 0<L<U<T):
        raise ValueError('Invalid radial or height ordering')
    cutter=[(R,0),(D,0),(B,L),(B,U),(F,U),(F,T),(R,T)]
    tail=[(A,H),(G,E),(G,T),(F,T),(F,Z),(0,Z)]
    controls=[(a+(c-a)/3,h),(c-(c-a)/3,H)]
    return [cutter,[(0,H)]+tail,[(0,h),(a,h),*controls,(c,H)]+tail], [[(0,0),(R,0),(R,S),(A,H),(0,H)],[(0,0),(R,0),(R,S),(A,H),(c,H),*controls[::-1],(a,h),(0,h)]]

def make(points,curve=None):
    edges=[]
    path=[]
    for i,(x,y) in enumerate(zip(points,points[1:]+points[:1])):
        if curve is not None and curve<i<=curve+2: continue
        if i==curve:
            edge=b.Edge.make_bezier(*[(r,0,z) for r,z in points[i:i+4]])
            path.extend([(v.X,v.Z) for v in (edge.position_at(j/160) for j in range(160))])
        elif x!=y:
            edge=b.Edge.make_line((x[0],0,x[1]),(y[0],0,y[1]))
            path.append(x)
        else: continue
        edges.append(edge)
    poly=Polygon(path)
    assert poly.is_valid
    solid=b.Solid.revolve(b.Face(b.Wire(edges)),360,b.Axis.Z)
    assert solid.is_valid and len(solid.solids())==1 and solid.volume>0
    assert abs(solid.volume-2*math.pi*poly.area*poly.centroid.x)<.01
    return solid,poly

def build():
    out.mkdir(parents=True,exist_ok=True)
    profiles0,cookies=profiles(params)
    for k,v in dict(outer_diameter=0,pusher_radial_clearance=-.1,depression_opening_diameter=39,depression_depth=7,body_wall=0,edge_wall=1.5,cutter_height=6).items():
        try: profiles(params|{k:v})
        except ValueError: continue
        raise AssertionError(k)
    changed,food=profiles(params|{'cookie_height':8})
    assert changed[1][0][1]==8 and changed[1][3][1]-8==7 and make(food[0])[0].volume>make(cookies[0])[0].volume
    report={}
    tools=[]
    sections=[]
    svg=ET.parse(src/'donut_v01_revolve_profiles.svg')
    for i,(name,points) in enumerate(zip(names,profiles0)):
        key=name[3:]
        path=svg.find(f".//*[@id='{key}']/*").get('d')
        coords=np.array(re.findall(r'[0-9.]+',path),float).reshape(-1,2)
        coords[:,1]=18-coords[:,1]
        data=list(ref['profiles'][key]['vertices_r_z_mm'])
        if i==2: data[2:2]=ref['ring_curve']['controls_r_z_mm']
        error=max(np.abs(coords-points).max(),np.abs(np.array(data)-points).max())
        assert error<.00001 and path.endswith('Z')
        tool,section=make(points,1 if i==2 else None)
        tools.append(tool)
        sections.append(section)
        tool.label=name
        step=out/(name+'.step')
        b.export_step(tool,step)
        check=b.import_step(step)
        assert check.is_valid and len(check.solids())==1 and abs(check.volume-tool.volume)<.001
        flat=tool.rotate(b.Axis.X,180).translate((0,0,15 if not i else 18))
        stl=out/(name+'.stl')
        b.export_stl(flat,stl,tolerance=.003,angular_tolerance=.035)
        m=trimesh.load_mesh(stl)
        assert m.is_volume and m.body_count==1 and m.euler_number==(2 if i else 0)
        assert abs(m.volume/tool.volume-1)<.001 and abs(m.bounds[0,2])<.001
        assert np.allclose(m.extents,[53.4,53.4,14.55 if i else 15],atol=.01)
        report[name]=dict(volume=tool.volume,mesh_volume=float(m.volume),dimensions=m.extents.tolist(),profile_error=float(error),faces=len(m.faces))
        if i:
            for dz in np.linspace(0,20,101):
                assert translate(section,yoff=dz).intersection(sections[0]).area<1e-8
            for dz in [0,.1,5,11.55,20]:
                common=tool.translate((0,0,dz)) & tools[0]
                assert common is None or common.volume<1e-6
            assert abs(tool.distance_to(tools[0]))<1e-7
            food,shape=make(cookies[i-1],4 if i==2 else None)
            sections.append(shape)
            variant=['filled','ring'][i-1]
            assert abs(food.volume-ref['derived']['ideal_volume_mm3'][variant])<.001
            report[name].update(cookie_mm3=food.volume,sheet_mm=food.volume/math.pi/22.5**2)
            b.export_step(b.Compound(children=[tools[0],tool]),out/(variant+'_seated.step'))
    b.export_step(b.Compound(children=[s.translate(((i-1)*62,0,0)) for i,s in enumerate(tools)]),out/'toolset.step')
    (out/'validation.json').write_text(json.dumps(report,indent=2))
    (out/'sections.json').write_text(json.dumps([list(s.exterior.coords) for s in sections]))
    print(report)

if __name__=='__main__': build()


