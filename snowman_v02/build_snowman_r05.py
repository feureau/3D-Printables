from build_snowman_r04 import *
previous=out
out=ROOT/'releases/05-inlays/65mm'
jobs=out/'print-jobs'
jobs.mkdir(exist_ok=True,parents=True)
project=out/'snowman_65mm_r05_vyper.3mf'
def design():
    base,hat,scarf=list(profiles())
    _,_,body,back,tips,rows,stats=base
    keep=body.buffer(-1.4).difference(unary_union(tips).buffer(2.25))
    bosses=[]
    pairs=[]
    for i,n,o,b,marks,_,_ in (hat,scarf):
        pocket=o.intersection(keep).buffer(-.85).buffer(.85).simplify(.003)
        assert pocket.geom_type=='Polygon' and not pocket.interiors
        bosses.append(pocket)
        opening=pocket.buffer(-.15).simplify(.001)
        plate=opening.buffer(-.70).simplify(.002)
        print(n,'boss area',pocket.area,'fit',pocket.boundary.distance(opening.boundary),'foot',polylabel(plate,tolerance=.01).distance(plate.boundary))
        adjusted=[]
        for k,m in enumerate(marks):
            if i==3 and k==5: continue
            dx,dy=({0:(1,-.5),1:(1,-.5)} if i==2 else {6:(-1.65,-1),9:(1,-1),2:(-1.95,-.6),3:(-2.15,-.6),4:(1.45,-.65)}).get(k,(0,0))
            core=affinity.translate(m.buffer(-.74),dx,dy).intersection(plate.buffer(-1.425))

            assert not core.is_empty and core.geom_type=="Polygon"
            m=core.buffer(.744).simplify(.002)
            adjusted.append(m)
            print(k,tuple(round(v,1) for v in m.bounds),round(m.distance(plate.boundary),2),round(m.difference(plate).area,2))
        print([round(min(t.distance(q) for q in adjusted if t is not q),2) for t in adjusted])
        pairs.append((i,n,opening,plate,adjusted))
    print('pockets gap',bosses[0].distance(bosses[1]),'displacement',sum(p.area for p in bosses)*1.5/body.area)
    return base,bosses,pairs
def view(base,bosses,pairs):
    fig=new_figure((8,6))
    axes=fig.subplots(1,2)
    for idx,ax in enumerate(axes):
        paint_region(ax,base[2],COLORS[0][0])
        paint_region(ax,unary_union(base[4]),COLORS[0][1])
        for p,(i,n,o,b,marks) in zip(bosses,pairs):
            paint_region(ax,p,"#ad8452")
            if idx:
                paint_region(ax,o,COLORS[i-1][0])
                paint_region(ax,unary_union(marks),COLORS[i-1][1])
        ax.autoscale()
        ax.set_aspect("equal")
        ax.set_title(["Stamped base","Flush inlays"][idx])
        ax.axis("off")
    fig.savefig(out/"preview.png",dpi=110)
def build():
    results={}
    solids=[]
    views=[]
    base,bosses,pairs=design()
    view(base,bosses,pairs)
    for i,n,o,b,tips in [(*base[:4],base[4]+bosses),*pairs]:
        rows,stats=chamfers(n,tips,b)
        assert all(r["run_mm"]==.60 for r in stats)
        heights=[3]*6+[3.8]*2 if i==1 else [3]*len(tips)
        print(n,"gap",min(r["root_gap_mm"] for r in stats),flush=True)
        ch=15 if i==1 else 10
        spec=dict(height=ch,rim_height=3,taper_height=3 if i==1 else 2,edge=.6,wall=1.2,rim_outer_offset_from_opening=3 if i==1 else 2.5)
        glue=polylabel(b,tolerance=.01)
        r=[0,10,6,5][i]
        grip=min(6,r-1.5)
        h=45 if i==1 else 35
        print('foot radius',r,flush=True)
        tools=[cutter(o,o.buffer(1.2).simplify(.002),spec,0) if i>1 else None,build_stamp_from_roots(b,3,rows,heights),None]
        meshes=[]
        rec=results[n]=dict(roots=stats,foot_radius=r,centre=[glue.x,glue.y],from_left_top=[glue.x-b.bounds[0],b.bounds[3]-glue.y])
        for j,(kind,tool) in enumerate(zip(['cutter','embosser','handle'],tools)):
            stem=f'{3*i-2+j:02}_{n}_{kind}'
            print(stem,flush=True)
            step=out/(stem+'.step')
            if tool is None:
                for ext in [".step",".stl"]: shutil.copyfile(previous/(stem+ext),out/(stem+ext))
                tool=bd.import_step(step)
            else:
                bd.export_step(tool,step)
                bd.export_stl(tool,step.with_suffix(".stl"))
            test=bd.import_step(step)
            assert test.is_valid and len(test.solids())==1
            m=trimesh.load_mesh(step.with_suffix('.stl'))
            rec[kind]=dict(mesh_checks(m,test),size=m.extents.tolist())
            meshes.append(m)
            placed=tool.translate((j*65,-i*80,0))
            placed.label=stem
            solids.append(placed)
        cut,stamp,handle=meshes
        back=section(stamp,2)
        foot=affinity.translate(section(handle,1),glue.x,glue.y)
        assert back.contains(foot) and back.contains(section(stamp,3.001))
        rec['foot_margin']=foot.distance(back.boundary)
        rec['clearances']=[]
        for z in (1,4,ch-.01):
            hole=Polygon(section(cut,z).interiors[0])
            clearance=hole.boundary.distance(back)
            assert hole.contains(back) and abs(clearance-.70)<.005
            rec['clearances'].append(clearance)
        top=section(stamp,5.99)
        assert top.hausdorff_distance(unary_union(tips))<.002
        if i==1:
            actual=section(stamp,6.79)
            assert len(polygons(actual))==2 and actual.hausdorff_distance(unary_union(bosses))<.002
            rec["rim"]=actual.distance(o.boundary)
            rec["displaced_mm3"]=actual.area*1.5
            rec["equivalent_sheet"]=5-actual.area*1.5/o.area
        else:
            p=bosses[i-2]
            assert p.contains(o) and actual.contains(o)
            rec["insert_gap"]=actual.boundary.distance(o)
            assert .147<rec["insert_gap"]<.151
        views.append((o,top,stamp))
        (out/'validation.json').write_text(json.dumps(results,indent=2,default=float))
    preset=out/"process.json"
    preset.write_text('{"layer_height":"0.15"}')
    generate(preset,project=project,profile_template=previous/"snowman_65mm_r04_vyper.3mf")
    bd.export_step(bd.Compound(children=solids),out/"toolset.step")
if __name__=="__main__": build()
