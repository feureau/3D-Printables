from build_r01 import *
from donut_orca import read_gcode,ZipFile
from shapely import MultiLineString
import trimesh
jobs=out/'print-jobs'
data={}
for label,count in [('tools',3),('handles',1)]:
    with ZipFile(jobs/f'nutcracker_r01_{label}.gcode.3mf') as z:
        for k in range(1,count+1):
            code=z.read(f'Metadata/plate_{k}.gcode')
            order,models,raft,sparse,s=read_gcode(code.decode())
            print(order,s['layer_height'],s['brim_type'],s['print_sequence'])
            assert s['layer_height']=='0.15' and s['brim_type']=='no_brim' and s['print_sequence']=='by object'
            for name,c in zip(order,[55,185]):
                heights=sorted(models[name])
                mesh=trimesh.load_mesh(out/(name+'.stl'))
                assert len(raft[name])==2 and abs(len(heights)*.15-mesh.extents[2])<.16
                rec=data[name]=dict(layers=len(heights),raft=sorted(raft[name]),sparse=len(sparse[name]))
                if name in names[1:3]:
                    assert not sparse[name]
                    x,y,_=mesh.bounds.mean(axis=0)
                    for h in ([1,1.8] if name==names[1] else [1]):
                        layer=models[name][heights[round((3+h)/.15)-1]]
                        actual=translate(union_all([MultiLineString(lines).buffer(w/2) for w,lines in layer.items()]),x-c,y-c)
                        tips=[r[0] for r in (main if name==names[1] else finish) if r[3]==h]
                        cover=[round(actual.intersection(t).area/t.area,3) for t in tips]
                        print(name,h,cover)
                        rec[str(h)]=cover
            (jobs/f'r01_{label}_{k}.gcode').write_bytes(code)
assert set(data)==set(names)
(out/'slice.json').write_text(json.dumps(data,indent=2))

