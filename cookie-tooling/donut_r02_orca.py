from build_donut_r02 import parts,out
from donut_orca import package, read_gcode
import sys, math, json
from zipfile import ZipFile
project=out/'donut_45mm_r02_vyper.3mf'
positions=((55,55),(185,185))
layout=[('Filled and handle',(0,0),[parts[1],parts[3]]),
        ('Ring and handle',(1,0),[parts[2],parts[4]]),
        ('Shared cutter (unchanged)',(0,-1),[parts[0]])]

if len(sys.argv)==1:
    package(project,parts,layout,positions)
else:
    report={}
    with ZipFile(sys.argv[1]) as z:
        for index,(_,_,names) in enumerate(layout,1):
            code=z.read(f'Metadata/plate_{index}.gcode')
            order,models,raft,sparse,s=read_gcode(code.decode())
            print(order,raft,[len(models[n]) for n in names])
            assert order==names
            for k,v in dict(layer_height='0.15',raft_layers='2',brim_type='no_brim',print_sequence='by object',enable_support='0').items():
                assert s[k]==v
            for n,pos in zip(names,positions):
                i=parts.index(n)
                heights=sorted(models[n])
                assert len(raft[n])==2 and max(raft[n])<min(heights)
                assert max(y-x for x,y in zip(heights,heights[1:]))<.151
                height=heights[-1]-heights[0]+.15
                assert abs(height-[15,6.55,6.55,45,45][i])<=.15001
                def radii(z):
                    return [math.dist(pt,pos) for lines in models[n][z].values() for line in lines for pt in line]
                last=radii(heights[-1])
                print(n,height,min(last),max(last))
                if i in (1,2):
                    assert not sparse[n]
                    center=min(radii(heights[-11]))
                    assert (center<5 if i==2 else center>18)
                if i<3: assert min(last)>21 and max(last)<23.2
                else: assert 4.5<max(last)<5.1 and 7.5<max(radii(heights[0]))<8.1
                report[n]=dict(height=height,layers=len(heights),raft=sorted(raft[n]),tip_path_radius=[min(last),max(last)])
            (out/f'print-jobs/donut_r02_plate_{index}.gcode').write_bytes(code)
    (out/'slice.json').write_text(json.dumps(report,indent=2))
