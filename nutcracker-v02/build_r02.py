from build_r01 import *
import shutil,tempfile
from zipfile import ZipFile
from donut_orca import generate,CONFIG,PROFILE,xml
from build_snowman_r03_orca import TEMPLATE,LAYOUT
from build_gingerbread_v2 import build_handle
from build_gingerbread_r03 import loft_band
from build import mesh_checks
import solid,build123d as bd,trimesh
old=out
out=old.parents[1]/'02-split-stamps'/'45mm'
jobs=out/'print-jobs'
jobs.mkdir(exist_ok=True,parents=True)
project=out/'nutcracker_r02_vyper.3mf'
parts=[f'{i*3+j+1:02}_{label}_{kind}' for i,label in enumerate(['body','hat','jacket']) for j,kind in enumerate(['cutter','embosser','handle'])]
layout=[(title,l[1],[parts[3*i+k] for k in (1,0,2)]) for i,(title,l) in enumerate(zip(['Body and pockets','Hat','Jacket'],LAYOUT))]
def package():
    with ZipFile(TEMPLATE) as z: files={k:z.read(k) for k in z.namelist()}
    cfg=ET.fromstring(files[CONFIG])
    for obj,n in zip(cfg.findall('object'),parts,strict=True):
        for key,value in [('name',n),('source_file',n+'.stl')]:
            for node in obj.findall(f".//metadata[@key='{key}']"): node.set('value',value)
        for node in obj.findall("metadata[@key='sparse_infill_density']"): obj.remove(node)
    files[CONFIG]=xml(cfg)
    with tempfile.TemporaryDirectory() as folder:
        tmp=Path(folder)
        with ZipFile(tmp/'template.3mf','w') as z:
            for k,v in files.items(): z.writestr(k,v)
        (tmp/'process.json').write_text('{}')
        generate(tmp/'process.json',template_path=tmp/'template.3mf',project=project,layout=layout,profile_template=old/'nutcracker_r01_tools.3mf')
def build_set():
    data={}
    tools=[]
    for i in [2,1,0]:
        opening=cuts[i]
        back=plate if not i else opening.buffer(-.45).simplify(.002)
        origin=Point(16,[-22.5,-6.7,-31.75][i])
        radius=4 if i else 8
        print(i,origin.distance(back.boundary),flush=True)
        assert back.contains(origin) and origin.distance(back.boundary)>radius and opening.contains(back)
        rec=data[parts[3*i+1]]=dict(clearance=back.distance(opening.boundary),centre=list(origin.coords[0]),foot_margin=origin.distance(back.boundary)-radius)
        if i:
            rows=[]
            for t,f,z,h,g,r in finish:
                if not opening.contains(t): continue
                run=min(r,back.boundary.distance(t)-.055)
                assert back.contains(t) and run>.1
                foot=t.buffer(run).simplify(.004)
                assert back.contains(foot) and foot.contains(t)
                rows.append((t,foot,z,h,run))
            assert len(rows)==[0,2,11][i]
            feet=[r[1] for r in rows]
            rec.update(runs=[r[-1] for r in rows],edge=min(f.distance(back.boundary) for f in feet),root_gap=min(gap(f,feet) for f in feet))
            assert rec['root_gap']>.12
            b=solid.Boundary()
            b.flat(back,0)
            b.sides(back,0,3)
            b.flat(back-union_all(feet),3)
            for t,f,z,h,r in rows:
                loft_band(b,t,f,3,z,3+h)
                b.flat(t,3+h)
            for n,tool in zip(parts[3*i+1:3*i+3],[b.finish(),build_handle(base_r=4,grip_r=3.25,flare_h=1.5,grip_h=31.5)]):
                bd.export_step(tool,out/(n+'.step'))
                bd.export_stl(tool,out/(n+'.stl'))
        for j,n in enumerate(parts[3*i:3*i+3]):
            if not i or not j:
                for ext in ['.step','.stl']:
                    shutil.copyfile(old/(names[[[0,1,5],[3],[4]][i][j]]+ext),out/(n+ext))
            check=bd.import_step(out/(n+'.step'))
            assert check.is_valid and len(check.solids())==1
            mesh=trimesh.load_mesh(out/(n+'.stl'))
            data.setdefault(n,{}).update(mesh_checks(mesh,check))
            tools.append(check.translate((j*55,-i*65,0)))
    (out/'validation.json').write_text(json.dumps(data,indent=2,default=float))
    package()
    bd.export_step(bd.Compound(children=tools),out/'toolset.step')
if __name__=='__main__': build_set()

