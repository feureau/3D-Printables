from pathlib import Path
import sys,json,copy,tempfile
import xml.etree.ElementTree as ET
import numpy as np
import build123d as bd
import matplotlib.pyplot as plt
from shapely import Polygon
from shapely.geometry.polygon import orient
from matplotlib.path import Path as PlotPath
from matplotlib.patches import PathPatch
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'cookie-tooling'))
from fixture import NS,path_region,polygons
from build import build,dimensions
from audit import verify_3mf
source=ET.parse(root/'inputs/snowman_v02_combined.svg').getroot()
expected=json.loads((root/'docs/validation.json').read_text())
out=root/'releases/01-depth-stop'
out.mkdir(exist_ok=True)
regions={}; report={}; package=bd.Mesher(); parts=[]
fig,ax=plt.subplots(figsize=(4,6))
def paint(region,color):
    for p in polygons(region):
        rings=[orient(p).exterior,*orient(p).interiors]
        paths=[PlotPath(np.array(r.coords)*[-1,1],closed=True) for r in rings]
        ax.add_patch(PathPatch(PlotPath.make_compound_path(*paths),facecolor=color,edgecolor='none'))
for index,name in enumerate(['vanilla','cocoa','red']):
    master=copy.deepcopy(source)
    for group in list(master):
        if group.tag==NS+'g' and not group.attrib['id'].startswith(name+'_'):
            master.remove(group)
    nodes=master.findall(NS+'g')
    wall=path_region(nodes[0][0]); opening=Polygon(wall.interiors[0])
    backing,detail=[path_region(g[0]) for g in nodes[1]]
    targets=expected['regions'][name]
    measured=dict(opening_dimensions_mm=dimensions(opening),opening_area_mm2=opening.area,minimum_embosser_clearance_mm=opening.boundary.distance(backing),minimum_detail_backing_setback_mm=backing.boundary.distance(detail),minimum_cutter_wall_mm=wall.exterior.distance(opening))
    for key,value in measured.items():np.testing.assert_allclose(value,targets[key],atol=.002,rtol=0)
    assert opening.contains_properly(backing) and backing.contains_properly(detail)
    regions[name]=opening
    paint(opening,['#efddbb','#73503b','#bb3944'][index]);paint(detail,['#bca581','#493326','#872932'][index])
    h,d,depth=(15,5,.7) if index==0 else (10,1.5,.4)
    stop=h-d-(1-depth)
    rim=3 if index==0 else 2.5
    cfg=dict(schema_version=1,units='mm',source_svg='pair.svg',main_cutter=dict(group_id=name+'_cutter',height=h,wall=1.2,edge=.6,taper_height=3 if index==0 else 2,rim_height=3,rim_outer_offset_from_opening=rim),embosser=dict(group_id=name+'_embosser',clearance_per_side=.45,backing=4,guide_length=stop-4,flange_thickness=3,flange_outer_offset_from_opening=rim,backing_face_to_stop=stop),dough=dict(base_thickness=d,backing_gap=1-depth),inlays=[],validation=dict(planar_regression_tolerance=.002),print_assumptions=dict(xy_compensation=0))
    folder=out/name;folder.mkdir(exist_ok=True)
    # Remove sub-micron segments left by the source union before CAD sewing.
    for node in master.iter(NS+'path'):
        original=path_region(node);p=original.simplify(.001,preserve_topology=True)
        error=original.boundary.hausdorff_distance(p.boundary)
        assert error<=.00101
        commands=[]
        for poly in polygons(p):
            for ring in [poly.exterior,*poly.interiors]:
                commands.append('M '+' L '.join(f'{x:.8f},{-y:.8f}' for x,y in list(ring.coords)[:-1])+' Z')
        node.set('d',' '.join(commands))
        measured[node.attrib['id']+'_max_delta_mm']=error
    for layer in nodes[1]: layer.set('data-height-mm',layer.attrib['data-z-end-mm'])
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);ET.ElementTree(master).write(tmp/'pair.svg')
        config=tmp/'pair.json';config.write_text(json.dumps(cfg))
        build(config,tmp,folder)
    for col,file in enumerate(sorted(folder.glob('0*.step'))):
        s=bd.import_step(file);b=s.bounding_box()
        placed=s.moved(bd.Location((index*45-b.min.X,col*58-b.min.Y,0)))
        placed.label=file.stem[3:];parts.append(placed);package.add_shape(placed)
    report[name]=measured
for name in ['red','cocoa']:assert regions[name].difference(regions['vanilla']).area<1e-7
assert regions['red'].intersection(regions['cocoa']).area<1e-7
bd.export_step(bd.Compound(children=parts),out/'complete_toolset.step');package.write(out/'complete_toolset.3mf')
assert len(bd.import_step(out/'complete_toolset.step').solids())==6
report['overlay_outside_base_mm2']={k:regions[k].difference(regions['vanilla']).area for k in ('red','cocoa')}
report['overlap_mm2']=regions['red'].intersection(regions['cocoa']).area
(out/'source-checks.json').write_text(json.dumps(report,indent=2))
ax.autoscale();ax.set_aspect('equal');ax.axis('off');ax.set_title('Snowman V02 • finished-cookie orientation');fig.savefig(out/'cookie-preview.png',dpi=180,bbox_inches='tight')

