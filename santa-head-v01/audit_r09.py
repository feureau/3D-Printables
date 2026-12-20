from build_santa_r09 import OUT, santa
from zipfile import ZipFile
import sys, json
import trimesh
from shapely import MultiLineString, union_all
from shapely.affinity import translate
sys.path.insert(0,str(santa.ROOT.parent/"snowman_v02"))
from audit_snowman_r03_orca import read_gcode
result={}
with ZipFile(OUT/"print-jobs/santa_r09.gcode.3mf") as z:
    for i in (1,2,3):
        order,models,raft,sparse,s=read_gcode(z.read(f"Metadata/plate_{i}.gcode").decode())
        for k,v in dict(layer_height="0.15",brim_type="outer_only",brim_width="8",brim_object_gap="0.1",raft_layers="0",print_sequence="by object").items():
            assert s[k]==v,(k,s[k])
        assert all(not raft[n] for n in order)
        result[str(i)]=order
        if i==1:
            n="02_base_embosser"
            assert not sparse[n]
            mesh=trimesh.load_mesh(OUT/(n+".stl"))
            x,y,_=mesh.bounds.mean(axis=0)
            last=models[n][max(models[n])]
            paths=translate(union_all([MultiLineString(lines).buffer(w/2) for w,lines in last.items()]),x-44,y-46)
            coverage=[paths.intersection(p).area/p.area for p in santa.polygons(santa.section(mesh,6.49))]
            assert min(coverage)>.90,coverage
            detail=santa.section(mesh,5.9).difference(santa.section(mesh,6.49))
            tips=[p for p in santa.polygons(detail) if p.area>.02]
            estimates=[]
            for height in sorted(models[n])[37:41]:
                layer=models[n][height]
                paths=translate(union_all([MultiLineString(lines).buffer(w/2) for w,lines in layer.items()]),x-44,y-46)
                estimates.append((height,[paths.intersection(p).area/p.area for p in tips]))
            print(estimates)
            height,cover=next((h,c) for h,c in reversed(estimates) if min(c)>.65)
            result["tapered_wall_layer_z_mm"]=height
            result["tapered_wall_coverage"]=cover
            result["smooth_boss_coverage"]=coverage
(OUT/"slice-audit.json").write_text(json.dumps(result,indent=2))
print(result)





