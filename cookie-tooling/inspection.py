"""Independent sections of exported meshes, fit checks, and engineering views."""
import numpy as np
import trimesh
import shapely
from shapely import MultiLineString, Polygon
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.collections import LineCollection

from fixture import check
from solid import offset

COLORS = ["#b97844","#368b82","#c99444"]


def section(mesh, height):
    segments = trimesh.intersections.mesh_plane(mesh,[0,0,1],[0,0,height])
    if not len(segments):
        return Polygon()
    return shapely.build_area(shapely.multilinestrings(np.round(segments[:,:,:2],7)))


def inspect_build(cfg,cutters,layers,names,meshes,report,out):
    es = cfg["embosser"]
    comp = cfg["print_assumptions"]["xy_compensation"]
    tol = cfg["validation"]["planar_regression_tolerance"]
    specs = [cfg["main_cutter"],*cfg["inlays"]]
    for (opening,_),spec,name,mesh in zip(cutters,specs,[names[0],*names[2:]],[meshes[0],*meshes[2:]]):
        heights = [spec["rim_height"]/2,spec["height"]-spec["taper_height"]-.01,
                   spec["height"]-spec["taper_height"]/2,spec["height"]-.0001]
        rows = []
        for z in heights:
            ring = section(mesh,z)
            check(isinstance(ring,Polygon) and len(ring.interiors)==1,"Broken cutter cross-section")
            actual = Polygon(ring.interiors[0])
            deviation = actual.boundary.hausdorff_distance(offset(opening,comp).boundary)
            check(deviation<tol,"Opening changed along blade")
            rows.append(dict(z_mm=z,opening_max_error_mm=deviation,min_wall_mm=ring.exterior.distance(actual)))
        check(abs(rows[-1]["min_wall_mm"]-spec["edge"])<tol,"Incorrect blade width")
        report["parts"][name]["sections"] = rows
    flange = section(meshes[1],es["flange_thickness"]/2)
    rim = section(meshes[0],cfg["main_cutter"]["rim_height"]/2)
    stop_area = flange.intersection(rim).area
    check(stop_area>0,"No stop contact")
    guide = section(meshes[1],es["flange_thickness"]+.5*(es["guide_length"]+es["backing"]))
    actual_opening = Polygon(rim.interiors[0])
    check(actual_opening.contains_properly(guide),"Guide interferes")
    clear = actual_opening.boundary.distance(guide)
    report["assembly"] = dict(stop_contact_mm2=stop_area,guide_clearance_mm=clear,travel=[])
    h = specs[0]["height"]
    rear = h+es["flange_thickness"]
    for lift in [0,h/4,h/2,h]:
        # Vertical polygon walls are prismatic between relief planes. Sample
        # each interval at its midpoint, including all rim and blade transitions.
        heights = np.unique(np.round(np.r_[h-np.unique(meshes[0].vertices[:,2]),
                                           rear+lift-np.unique(meshes[1].vertices[:,2])],6))
        max_area = 0
        for a,b in zip(heights,heights[1:]):
            z = (a+b)/2
            first = section(meshes[0],h-z)
            second = section(meshes[1],rear+lift-z)
            max_area = max(max_area,first.intersection(second).area)
        check(max_area<1e-6,"Interference in assembled meshes")
        report["assembly"]["travel"].append(dict(lift_mm=lift,max_section_overlap_mm2=max_area))
    report["assembly"]["finished_inlay_clearance_mm"] = []
    for spec,mesh in zip(cfg["inlays"],meshes[2:]):
        finished = Polygon(section(mesh,spec["rim_height"]/2).interiors[0])
        boss = next(l for l in layers if l.name==spec["boss_group_id"])
        check(boss.region.contains_properly(finished),"Finished insert exceeds its pocket")
        report["assembly"]["finished_inlay_clearance_mm"].append(boss.region.boundary.distance(finished))
    start = es["flange_thickness"]+es["guide_length"]
    levels = sorted({v for l in layers for v in (l.start,l.end)})
    for a,b in zip(levels,levels[1:]):
        z = (a+b)/2
        expected = shapely.union_all([l.region for l in layers if l.start<=z<l.end])
        measured = section(meshes[1],start+z)
        check(expected.symmetric_difference(measured).area<.005 and expected.boundary.hausdorff_distance(measured.boundary)<tol,"Relief section mismatch")
    report["assembly"]["relief_intervals_verified"] = list(zip(levels,levels[1:]))
    views(meshes,names,h,rear,layers,cfg,out)


def new_figure(size):
    fig = Figure(figsize=size,layout="constrained",facecolor="#faf8f4")
    FigureCanvasAgg(fig)
    return fig


def render(ax, meshes, elev, azim, title):
    from render import orthographic
    ax.imshow(orthographic(meshes,COLORS,elev,azim),interpolation='lanczos')
    ax.set_axis_off()
    ax.set_facecolor("#faf8f4")
    ax.set_title(title,fontsize=12)


def views(meshes,names,h,rear,layers,cfg,out):
    plate=[]
    x=0
    for m in meshes:
        p=m.copy()
        p.apply_translation([x-p.bounds[0,0],-p.bounds[0,1],0])
        plate.append(p)
        x+=p.extents[0]+6
    fig=new_figure((12,5))
    render(fig.add_subplot(),plate,48,-72,"Toolset  •  print orientation")
    fig.savefig(out/"preview.png",dpi=160)
    fig=new_figure((12,9))
    for i,(e,a,title) in enumerate([(90,-90,"Tool faces"),(0,-90,"Side"),(-85,-90,"Underside")]):
        render(fig.add_subplot(2,2,i+1),plate,e,a,title)
    used=[]
    for m,world in zip(meshes[:2],[h,rear]):
        p=m.copy()
        p.apply_transform(np.diag([1.,-1.,-1.,1.]))
        p.apply_translation([0,0,world])
        used.append(p)
    exploded=[p.copy() for p in used]
    exploded[1].apply_translation([0,0,10])
    render(fig.add_subplot(2,2,4),exploded,21,-57,"Exploded  •  use orientation")
    fig.savefig(out/"tool-views.png",dpi=135)
    fig=new_figure((12,6))
    render(fig.add_subplot(1,2,1),used,19,-65,"Seated depth stop")
    ax=fig.add_subplot(1,2,2)
    point=layers[-1].region.representative_point()
    for i,m in enumerate(used):
        segments=trimesh.intersections.mesh_plane(m,[0,1,0],[0,-point.y,0])
        ax.add_collection(LineCollection(segments[:,:,[0,2]],colors=COLORS[i],linewidths=1.5))
    ax.autoscale()
    ax.axhline(cfg["dough"]["base_thickness"],color="#876655",ls="--",lw=.9,label="Original dough top")
    ax.axhline(h,color="#4c5754",ls=":",lw=.9,label="Rim / flange contact")
    ax.axhline(0,color="#817e76",lw=1)
    ax.set(aspect="equal",xlabel="X (mm)",ylabel="Height above work surface (mm)",title="Section through relief")
    ax.legend(fontsize=8)
    fig.savefig(out/"assembly-section.png",dpi=150)



