from build_snowman_r03 import *
from build_snowman_v2 import build_handle
from solid import cutter
from shapely.ops import nearest_points
from build_snowman_r03_orca import generate,LAYOUT
out=ROOT/'releases/04-larger/65mm'
jobs=out/'print-jobs'
jobs.mkdir(parents=True,exist_ok=True)
project=out/'snowman_65mm_r04_vyper.3mf'
def scale(p):
    return affinity.scale(p,65/45,65/45,origin=(0,0))
def details(name,d,b):
    tips=[]
    for k,p in enumerate(sorted(polygons(d),key=lambda p:-p.area)):
        if name=='vanilla':
            q=scale(p)
            if k==0:
                q=Polygon(q.exterior).buffer(.32)-Polygon(q.interiors[0]).buffer(-.13)
            elif k==1: q=affinity.translate(q.buffer(.22),yoff=-1.3)
            elif k>3: q=affinity.translate(q,yoff=.75)
        else:
            if name=='red' and k in (1,4,10): continue
            dx,dy=({0:(0,.9),1:(0,-.9)} if name=='cocoa' else {9:(1.45,-.25),0:(0,.48),2:(0,.65),3:(-1,-.25),5:(-1.65,-.05),7:(1.65,-.05),6:(1,.25)}).get(k,(0,0))
            core=affinity.translate(scale(p.buffer(-.35)),dx,dy).intersection(b.buffer(-1.49))
            assert core.geom_type=='Polygon' and not core.is_empty
            if name=="red" and k in (9,11,13):
                from shapely import box
                core=core.intersection(box(-80,-80,0,core.bounds[3]-.65))
            q=core.buffer(.73)
        tips.append(q.simplify(.003))
    # Move neighbouring strokes apart in small increments within the backing.
    for _ in range(60):
        for i in range(len(tips)):
            for j in range(i):
                dist=tips[i].distance(tips[j])
                if dist>=3.20 or dist==0: continue
                a,c=nearest_points(tips[i],tips[j])
                for idx,sign in [(i,1),(j,-1)]:
                    t=sign*min(.12,(3.21-dist)*.4)/dist
                    q=affinity.translate(tips[idx],(a.x-c.x)*t,(a.y-c.y)*t)
                    if b.contains(q) and q.distance(b.boundary)>.68: tips[idx]=q
                    elif name=="red":
                        for dx,dy in [((a.x-c.x)*t,0),(0,(a.y-c.y)*t)]:
                            q=affinity.translate(tips[idx],dx,dy)
                            if b.contains(q) and q.distance(b.boundary)>.68: tips[idx]=q
    assert all(b.contains(t) and not t.buffer(-.79).is_empty for t in tips)
    return tips
def profiles():
    for i,n,stem,o,_,_,d in inputs():
        opening=scale(o).simplify(.003)
        b=opening.buffer(-.7).simplify(.002)
        tips=details(n,d,b)
        rows,stats=chamfers(n,tips,b)
        print(n,len(tips),[(round(r['root_gap_mm'],2),r['run_mm']) for r in stats],flush=True)
        yield i,n,opening,b,tips,rows,stats
def build():
    results={}
    solids=[]
    views=[]
    for i,n,o,b,tips,rows,stats in profiles():
        ch=15 if i==1 else 10
        spec=dict(height=ch,rim_height=3,taper_height=3 if i==1 else 2,edge=.6,wall=1.2,rim_outer_offset_from_opening=3 if i==1 else 2.5)
        glue=polylabel(b,tolerance=.01)
        r=min([0,10,7,6][i],int((glue.distance(b.boundary)-.8)*2)/2)
        grip=min(6,r-1.5)
        h=45 if i==1 else 35
        print('foot radius',r,flush=True)
        tools=[cutter(o,o.buffer(1.2).simplify(.002),spec,0),build_stamp_from_roots(b,3,rows),build_handle(r,2,r-grip,grip,h-2-r+grip)]
        meshes=[]
        rec=results[n]=dict(roots=stats,foot_radius=r,centre=[glue.x,glue.y],from_left_top=[glue.x-b.bounds[0],b.bounds[3]-glue.y])
        for j,(kind,tool) in enumerate(zip(['cutter','embosser','handle'],tools)):
            stem=f'{3*i-2+j:02}_{n}_{kind}'
            print(stem,flush=True)
            step=out/(stem+'.step')
            bd.export_step(tool,step)
            bd.export_stl(tool,step.with_suffix('.stl'))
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
        views.append((o,top,stamp))
        (out/'validation.json').write_text(json.dumps(results,indent=2,default=float))
    assert all(views[0][0].buffer(.01).covers(v[0]) for v in views[1:])
    assert views[1][0].disjoint(views[2][0])
    preset=out/'process.json'
    preset.write_text('{"layer_height":"0.15"}')
    generate(preset,project=project,profile_template=OUT/'snowman_45mm_r03_vyper.3mf')
    fig=new_figure((11,5))
    axes=fig.subplots(1,4)
    for ax,(o,t,m),colors,title in zip(axes[1:],views,COLORS,['Body','Hat','Scarf']):
        paint_region(axes[0],o,colors[0])
        paint_region(axes[0],t,colors[1])
        ax.imshow(orthographic([m],['#aa7950'],64,-90,pixels=920))
        ax.set_title(title)
    axes[0].set_title('65 mm transfer')
    axes[0].autoscale()
    for ax in axes: ax.set_aspect('equal');ax.axis('off')
    fig.savefig(out/'preview.png',dpi=150,bbox_inches='tight')
    bd.export_step(bd.Compound(children=solids),out/'toolset.step')
if __name__=='__main__':
    if '--inspect' in sys.argv: list(profiles())
    else: build()


