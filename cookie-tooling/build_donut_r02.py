"""Donut R02. Keep original food faces and replace the stops with flat backs."""
from build_donut import b, make, profiles, params, names, out as old, json, np, trimesh
from shutil import copyfile
from shapely.affinity import translate

out=old.parents[1]/'02-lipless'/'45mm'
parts=[names[0],'02_filled_lipless','03_ring_lipless','04_filled_handle','05_ring_handle']

def main():
    (out/'print-jobs').mkdir(parents=True,exist_ok=True)
    for ext in ['.step','.stl']:
        copyfile(old/(names[0]+ext),out/(parts[0]+ext))
    cutter=b.import_step(out/(parts[0]+'.step'))
    tools=[cutter]
    base,food=profiles(params)
    sections=[make(base[0])[1]]
    handle,hpath=make([(0,0),(8,0),(8,2),(5,5),(5,45),(0,45)])
    report={}
    for i in (1,2):
        face=base[i][:-4]
        assert face[-1]==(22.05,3.45) or np.allclose(face[-1],(22.05,3.45))
        tool,path=make(face+[(22.05,10),(0,10)],1 if i==2 else None)
        sections.extend([path,make(food[i-1],4 if i==2 else None)[1]])
        original=b.import_step(old/(names[i]+'.step'))
        assert abs((original & tool).volume-tool.volume)<.001
        placed=handle.translate((0,0,10))
        assert abs(tool.distance_to(placed))<1e-6
        for dz in np.linspace(-3,20,116):
            for poly in (path,translate(hpath,yoff=10)):
                assert translate(poly,yoff=dz).distance(sections[0])>=.449999
        for dz in [-3,0,4,12,20]:
            for obj in [tool,placed]:
                assert obj.translate((0,0,dz)).distance_to(cutter)>.44999
        b.export_step(b.Compound([cutter,tool,placed]),out/(parts[i]+'_assembly.step'))
        tools.append(tool)
    tools.extend([handle,handle])
    for i,(name,tool) in enumerate(zip(parts,tools)):
        if i:
            b.export_step(tool,out/(name+'.step'))
            flat=tool.rotate(b.Axis.X,180).translate((0,0,10)) if i<3 else tool
            b.export_stl(flat,out/(name+'.stl'),tolerance=.003,angular_tolerance=.035)
        check=b.import_step(out/(name+'.step'))
        assert check.is_valid and len(check.solids())==1 and abs(check.volume-tool.volume)<.001
        mesh=trimesh.load_mesh(out/(name+'.stl'))
        assert mesh.is_volume and mesh.body_count==1 and abs(mesh.volume/tool.volume-1)<.001
        assert np.allclose(mesh.extents,[[53.4,53.4,15],[44.1,44.1,6.55],[16,16,45]][0 if not i else 1 if i<3 else 2],atol=.01)
        assert abs(mesh.bounds[0,2])<.001
        report[name]=dict(mm=mesh.extents.tolist(),volume_mm3=tool.volume,mesh_mm3=float(mesh.volume))
    b.export_step(b.Compound(children=[t.translate((i*60,0,0)) for i,t in enumerate(tools)]),out/'toolset.step')
    (out/'validation.json').write_text(json.dumps(report,indent=2))
    (out/'sections.json').write_text(json.dumps([list(p.exterior.coords) for p in sections+[hpath]]))
    copyfile(old/'cookie-preview.png',out/'cookie-preview.png')
    print(report)

if __name__=='__main__': main()

