from build_donut import out,names,root
import sys,json,tempfile
from zipfile import ZipFile,ZIP_DEFLATED
import xml.etree.ElementTree as ET
sys.path.insert(0,str(root.parent/'snowman_v02'))
from build_snowman_r03_orca import generate,MODEL,CONFIG,PROFILE,CORE,PRODUCTION,meta,xml
from audit_snowman_r03_orca import read_gcode
base=root.parent/'cookie-tooling/releases'
template=base/'02-gingerbread-v05/gingerbread_v05_v2_toolset.3mf'
profile=base/'05-larger-gap-and-waves/gingerbread_45mm_r05_vyper.3mf'
project=out/'donut_45mm_r01_vyper.3mf'
positions=((50,50),(195,120),(50,202))
def package(project, names, layout, positions):
    with ZipFile(template) as z:
        files={k:z.read(k) for k in z.namelist()}
    model=ET.fromstring(files[MODEL])
    cfg=ET.fromstring(files[CONFIG])
    ids=set()
    for i,obj in enumerate(cfg.findall('object')):
        if i>=len(names):
            cfg.remove(obj)
            continue
        ids.add(obj.get('id'))
        for node in obj.findall(".//metadata[@key='name']"): node.set('value',names[i])
        for node in obj.findall(".//metadata[@key='source_file']"): node.set('value',names[i]+'.stl')
        for node in obj.findall("metadata[@key='sparse_infill_density']"): obj.remove(node)
        if i in (1,2): meta(obj,'sparse_infill_density','100%')
    rel='3D/_rels/3dmodel.model.rels'
    links=ET.fromstring(files[rel])
    for group,attr in [('resources','id'),('build','objectid')]:
        parent=model.find(CORE+group)
        for node in list(parent):
            if node.get(attr) in ids: continue
            if attr=='id':
                file=node.find('.//'+CORE+'component').get(PRODUCTION+'path')
                files.pop(file.lstrip('/'))
                for link in list(links):
                    if link.get('Target').endswith(file.split('/')[-1]): links.remove(link)
            parent.remove(node)
    ET.register_namespace("",links.tag[1:].split("}")[0])
    files[rel]=xml(links)
    files[MODEL]=xml(model)
    files[CONFIG]=xml(cfg)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=out.__class__(tmp)
        with ZipFile(tmp/'template.3mf','w') as z:
            for k,v in files.items(): z.writestr(k,v)
        with ZipFile(profile) as z: p=json.loads(z.read(PROFILE))
        p['layer_height']='0.15'
        (tmp/'process.json').write_text(json.dumps(p))
        generate(tmp/'process.json',template_path=tmp/'template.3mf',project=project,layout=layout,positions=positions,profile_template=profile)
if __name__=='__main__' and len(sys.argv)==1:
    package(project,names,[('Donut 45 mm',(0,0),names)],positions)
elif __name__=='__main__':
    with ZipFile(sys.argv[1]) as z:
        code=z.read('Metadata/plate_1.gcode')
        order,models,raft,sparse,s=read_gcode(code.decode())
        print(order,raft,[len(models[n]) for n in names],s.get('layer_height'))
        assert order==names and all(s[k]==v for k,v in dict(layer_height='0.15',raft_layers='2',brim_type='no_brim',print_sequence='by object',enable_support='0').items())
        report={}
        for i,n in enumerate(names):
            heights=sorted(models[n])
            assert len(raft[n])==2 and max(raft[n])<min(heights)
            assert max(y-x for x,y in zip(heights,heights[1:]))<=.150011
            assert abs(heights[-1]-heights[0]+.15-(14.55 if i else 15))<=.15001
            if i: assert not sparse[n]
            import math
            def radii(z):
                return [math.dist(pt,positions[i]) for lines in models[n][z].values() for line in lines for pt in line]
            last=radii(heights[-1])
            print(n,min(last),max(last))
            assert min(last)>21 and max(last)<23.2
            if i:
                center=min(radii(heights[-11]))
                assert (center<5 if i==2 else center>18)
            report[n]=dict(layers=len(heights),raft=sorted(raft[n]),tip_path_radius=[min(last),max(last)])
        (out/'slice.json').write_text(json.dumps(report,indent=2))
        (out/'print-jobs/donut_45mm_r01_vyper.gcode').write_bytes(code)




