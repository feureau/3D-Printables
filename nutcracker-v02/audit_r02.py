from build_r02 import *
from donut_orca import read_gcode
from shapely import MultiLineString
from build_snowman_r03_orca import POSITIONS
from render import orthographic
data={}
meshes=[]
with ZipFile(jobs/'r02.gcode.3mf') as z:
    for i,(_,_,group) in enumerate(layout):
        code=z.read(f'Metadata/plate_{i+1}.gcode')
        order,models,raft,sparse,s=read_gcode(code.decode())
        print(order)
        assert order==group and s['layer_height']=='0.15' and s['brim_type']=='no_brim' and s['print_sequence']=='by object'
        for n,(cx,cy) in zip(order,POSITIONS):
            heights=sorted(models[n])
            m=trimesh.load_mesh(out/(n+'.stl'))
            assert len(raft[n])==2 and abs(len(heights)*.15-m.extents[2])<.16
            rec=data[n]=dict(layers=len(heights),raft=sorted(raft[n]),sparse=len(sparse[n]))
            if n.endswith('embosser'):
                assert not sparse[n]
                x,y,_=m.bounds.mean(axis=0)
                for h in ([1] if i else [1,1.8]):
                    layer=models[n][heights[round((3+h)/.15)-1]]
                    actual=translate(union_all([MultiLineString(lines).buffer(w/2) for w,lines in layer.items()]),x-cx,y-cy)
                    tips=[r[0] for r in (finish if i else main) if r[3]==h and cuts[i].contains(r[0])]
                    cov=[round(actual.intersection(t).area/t.area,3) for t in tips]
                    print(n,cov)
                    assert min(cov)>.9
                    rec[str(h)]=cov
            m.apply_translation(-m.bounds.mean(axis=0))
            m.apply_translation(((parts.index(n)%3)*45,[0,-44,-73][i],m.extents[2]/2))
            meshes.append(m)
        (jobs/f'r02_{i+1}.gcode').write_bytes(code)
(out/'slice.json').write_text(json.dumps(data,indent=2))
orthographic(meshes,['#e2a564','#62b4bc','#7497ae'],64,-84,2200).save(out/'tools.png')
