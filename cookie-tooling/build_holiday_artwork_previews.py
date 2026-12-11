"""Build Santa and Nutcracker artwork review sheets from editable vector contours."""
from pathlib import Path
import json
import re
from zipfile import ZipFile

import matplotlib.pyplot as plt
from matplotlib.path import Path as PlotPath
from matplotlib.patches import PathPatch
import numpy as np
from PIL import Image
from shapely import LineString, Polygon, Point
from shapely.affinity import scale, translate
from shapely.geometry.polygon import orient

ROOT = Path(__file__).resolve().parent.parent
GOLD, RED, INCISED, RED_INCISED = "#e5ab55", "#b83235", "#a96835", "#7f2428"


def path(data):
    tokens = iter(re.findall(r"[MLCQ]|[-+]?(?:\d*\.\d+|\d+)", data))
    points = []
    for command in tokens:
        def point():
            return np.array([float(next(tokens)), float(next(tokens))])
        if command in {"M", "L"}:
            points.append(point())
        else:
            start = points[-1]
            first, second = point(), point()
            if command == "Q":
                points.extend((1-t)**2*start + 2*(1-t)*t*first + t*t*second
                              for t in np.linspace(0, 1, 25)[1:])
            else:
                end = point()
                points.extend((1-t)**3*start + 3*(1-t)**2*t*first + 3*(1-t)*t*t*second + t**3*end
                              for t in np.linspace(0, 1, 25)[1:])
    return points


def region(data):
    result = Polygon(path(data))
    assert result.is_valid, data
    return result


def stroke(data, width):
    return LineString(path(data)).buffer(width/2, quad_segs=12)


def oval(x,y,rx,ry):
    return scale(Point(x,y).buffer(1,quad_segs=24),rx,ry,origin=(x,y))


def pieces(shape):
    return [shape] if shape.geom_type == "Polygon" else list(shape.geoms)


def draw(ax, shape, color, **kwargs):
    for polygon in pieces(shape):
        if polygon.is_empty:
            continue
        polygon=orient(polygon)
        paths=[PlotPath(np.asarray(ring.coords),closed=True) for ring in (polygon.exterior,*polygon.interiors)]
        ax.add_patch(PathPatch(PlotPath.make_compound_path(*paths),facecolor=color,edgecolor="none",**kwargs))


def santa():
    base=region("M 220 395 C 286 153 473 38 645 34 C 832 25 959 125 1024 300 C 1031 314 1082 313 1118 373 C 1168 459 1119 571 1035 607 C 1092 658 1106 750 1057 827 C 1096 925 1037 1030 949 1068 C 907 1150 836 1196 752 1176 C 659 1250 532 1255 445 1176 C 361 1196 287 1144 247 1059 C 153 1017 110 921 145 822 C 89 747 113 659 181 598 C 143 532 173 451 220 395")
    cap=region("M 304 353 C 363 198 484 119 619 104 C 788 81 907 173 968 332 C 936 339 905 362 887 388 C 745 289 496 281 311 373 Q 293 376 304 353")
    nose=oval(607,656,67,55)
    details=[
        stroke("M 307 370 C 265 398 233 437 222 480 C 212 518 229 549 250 553 Q 259 555 267 552 C 418 430 695 424 850 525",26),
        stroke("M 981 361 C 1034 361 1069 407 1066 455 C 1064 507 1028 539 979 535 C 930 531 898 491 900 444 C 904 395 936 362 981 361",27),
        oval(479,589,28,29),oval(739,589,28,29),
        stroke("M 517 664 C 442 648 420 711 338 701 Q 284 683 298 740 C 324 831 512 861 601 744 C 679 858 875 832 910 744 Q 923 685 875 703 C 790 714 769 651 692 663",30),
        stroke("M 552 846 C 580 887 634 890 662 847",32),
        stroke("M 348 502 C 320 536 305 627 321 664 Q 327 683 338 701",25),
        stroke("M 850 525 C 878 564 898 636 880 662 Q 878 686 875 703",25),
        stroke("M 241 609 C 173 647 158 733 213 789 C 167 850 166 944 221 982 Q 253 1003 286 987 C 293 1073 375 1158 460 1107 C 509 1201 672 1209 736 1109 C 822 1159 902 1076 917 994 C 996 1013 1045 894 988 796 C 1052 760 1029 650 966 620",26),
    ]
    # Keep the gold details clear of the two plain red overlays.
    band = details[0].difference(cap)
    details = [band, *(g.difference(cap.buffer(13).union(nose.buffer(13))) for g in details[1:])]
    connected_face = band.union(details[6]).union(details[7]).union(details[4])
    assert connected_face.geom_type == "Polygon" and connected_face.is_valid
    details = [connected_face, *details[1:4], details[5], *details[8:]]
    return base, [("Cap",cap),("Nose",nose)], details, []


def nutcracker():
    base=region("M 438 314 C 430 259 409 187 410 144 C 406 79 501 31 619 31 C 733 30 838 75 838 146 C 837 188 818 261 806 313 Q 865 344 854 392 C 901 415 892 472 857 498 Q 848 528 836 549 C 879 569 887 661 883 742 Q 893 773 883 808 C 883 852 850 889 804 881 Q 812 920 778 935 L 771 1048 C 813 1068 830 1107 817 1147 C 804 1181 764 1190 708 1190 Q 649 1191 619 1178 Q 586 1192 530 1190 C 467 1190 430 1181 419 1146 C 407 1105 425 1067 467 1048 L 459 934 Q 426 920 435 881 C 391 889 357 851 356 807 Q 347 773 358 744 C 353 660 362 570 403 549 Q 391 528 384 498 C 348 472 344 417 386 391 Q 376 345 438 314")
    edge=base.buffer(-13,quad_segs=12)
    hat_region=region("M 427 147 C 426 89 513 42 618 42 C 724 42 816 87 821 145 C 823 176 805 258 794 296 C 744 262 500 262 450 296 C 441 250 425 177 427 147").intersection(edge)
    # A single connected classical emblem combines petals, collar and finial.
    fleur=region("M 626 58 C 602 83 585 104 592 131 C 597 151 611 168 615 194 L 606 194 C 597 168 582 142 559 137 C 532 131 513 149 516 174 C 518 194 532 202 549 203 C 540 192 552 177 566 177 C 579 177 589 188 595 200 L 591 200 C 573 200 572 226 590 227 L 603 228 Q 596 245 592 249 Q 605 252 611 247 Q 616 260 626 269 Q 637 260 641 247 Q 650 252 660 249 Q 655 243 649 228 L 662 227 C 680 226 678 200 660 200 L 657 200 C 663 188 673 177 685 177 C 701 177 712 192 703 203 C 720 202 734 194 736 174 C 739 149 720 131 693 137 C 670 142 654 168 646 194 L 637 194 C 641 168 655 151 660 131 C 666 104 650 83 626 58").buffer(1.5).buffer(-1.5)
    fleur=translate(scale(fleur,xfact=.89,yfact=.89,origin=(626,154)),yoff=-3)
    assert hat_region.contains_properly(fleur)
    jacket=region("M 452 536 Q 495 519 536 528 Q 620 557 706 528 Q 748 519 790 536 L 851 583 C 882 624 879 690 874 746 L 779 749 L 779 806 Q 778 858 799 890 Q 805 916 777 922 L 464 922 Q 435 916 442 890 Q 465 848 461 804 L 462 748 L 368 746 C 363 678 362 619 383 585 Z").intersection(edge)
    beard=region("M 527 529 Q 617 548 711 529 C 727 562 708 592 685 598 Q 684 628 651 625 Q 641 655 620 651 Q 599 653 588 625 Q 559 633 555 602 Q 525 603 527 529")
    epaulette_left=region("M 370 589 Q 390 544 422 543 L 463 543 Q 493 549 489 580 Q 490 603 459 604 L 389 604 Q 374 603 370 589")
    epaulette_right=scale(epaulette_left,xfact=-1,yfact=1,origin=(620,0))
    straps=stroke("M 461 570 L 742 789",41).union(stroke("M 779 570 L 501 789",41))
    belt=region("M 449 758 Q 622 746 792 758 L 792 819 Q 620 827 449 819")
    simplified=jacket.difference(beard.union(epaulette_left).union(epaulette_right))
    red_uniform=simplified.difference(straps.union(belt))
    # Keep the Boolean pieces separate. Red sleeves remain part of their connected regions.
    faithful=[("Hat with fleur-de-lis opening",hat_region.difference(fleur))]
    faithful.extend((f"Jacket {n}",p) for n,p in enumerate(sorted(pieces(red_uniform),key=lambda x:(x.centroid.y,x.centroid.x)),1))
    detail=[
        stroke("M 449 329 C 546 310 693 310 792 329",23),
        stroke("M 467 351 C 428 401 425 478 477 523",23),
        stroke("M 773 351 C 812 401 815 478 763 523",23),
        oval(551,387,19,19),oval(694,387,19,19),
        stroke("M 596 423 Q 623 397 648 423 Q 653 444 624 446 Q 595 445 596 423",22),
        stroke("M 494 441 C 519 472 551 475 603 447",24),
        stroke("M 639 447 C 686 474 725 470 748 441",24),
        stroke("M 562 507 L 683 507 L 683 548 L 562 548 L 562 507",20),
        *[stroke(f"M {x} 510 L {x} 544",18) for x in (592,622,652)],
        stroke("M 548 584 Q 575 616 595 609 Q 619 645 643 611 Q 671 620 692 584",23),
        stroke("M 480 1030 Q 613 1019 762 1030",24),
        stroke("M 621 954 Q 618 1048 621 1157",24),
        stroke("M 369 796 Q 410 785 451 796",21),stroke("M 789 796 Q 832 785 874 796",21),
    ]
    buckle=stroke("M 569 769 Q 565 819 584 825 L 658 825 Q 678 822 673 771 Q 672 758 653 757 L 586 757 Q 571 757 569 769",22)
    decorated=detail+[buckle]
    simplified_red=[("Hat",hat_region),("Continuous jacket",simplified)]
    return (base,faithful,decorated,[]), (base,simplified_red,detail,[fleur,straps.intersection(simplified),belt.intersection(simplified),buckle.intersection(simplified)])


def bounds_for(ax, base):
    x,y,X,Y=base.bounds
    ax.set(xlim=(x-35,X+35),ylim=(Y+30,y-30),aspect="equal")
    ax.axis("off")


def cookie(ax, design):
    base, overlays, marks, coloured_marks=design
    draw(ax, base,GOLD)
    for _,shape in overlays: draw(ax,shape,RED)
    covered=overlays[0][1]
    for _,shape in overlays[1:]: covered=covered.union(shape)
    for g in marks: draw(ax,g.intersection(base).difference(covered),INCISED)
    for g in coloured_marks: draw(ax,g,RED_INCISED)


def svg_path(shape, k, origin):
    commands=[]
    for p in pieces(shape):
        if p.is_empty: continue
        for ring in (p.exterior,*p.interiors):
            pts=", ".join(f"{(x-origin[0])*k:.4f} {(y-origin[1])*k:.4f}" for x,y in ring.coords[:-1])
            commands.append(f"M {pts} Z")
    return " ".join(commands)


def export(design, alternative, slug, height):
    base, overlays, marks, red_marks=design
    folder=ROOT/slug
    out=folder/"previews"
    out.mkdir(exist_ok=True)
    px,py,pX,pY=base.bounds
    factor=height/(pY-py)
    width=(pX-px)*factor
    assert base.is_valid and all(p.is_valid and base.covers(p) for _,p in overlays)
    covered=Polygon()
    metrics=[]
    for name,shape in overlays:
        assert shape.intersection(covered).area<1e-6
        covered=covered.union(shape)
        bounds=shape.bounds
        metrics.append({"name":name,"width_mm":round((bounds[2]-bounds[0])*factor,3),
                        "height_mm":round((bounds[3]-bounds[1])*factor,3),
                        "area_mm2":round(shape.area*factor**2,3),
                        "interior_openings":len(shape.interiors),
                        "minimum_aperture_bridge_mm":round(min(Polygon(ring).distance(shape.exterior) for ring in shape.interiors)*factor,3) if shape.interiors else None,
                        "edge_setback_mm":round(shape.distance(base.boundary)*factor,3)})
    paths=[("base",base,GOLD), *((name,p,RED) for name,p in overlays)]
    paths.extend(("gold-stamp-detail",m.intersection(base).difference(covered),INCISED) for m in marks)
    paths.extend(("red-stamp-detail",m,RED_INCISED) for m in red_marks)
    body="\n".join(f'<path data-region="{name}" d="{svg_path(p,factor,(px,py))}" fill="{color}" fill-rule="evenodd"/>'
                   for name,p,color in paths if not p.is_empty)
    (out/"finished-cookie-artwork.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.4f}mm" height="{height}mm" viewBox="0 0 {width:.4f} {height}">\n{body}\n</svg>\n')
    (out/"preview-measurements.json").write_text(json.dumps({
        "provisional_finished_size_mm":[round(width,3),height],
        "continuous_base":True,"red_component_count":len(overlays),"total_dough_components":len(overlays)+1,
        "red_components":metrics,"artwork_stage":"preview; tooling and physical validation pending"
    },indent=2)+"\n")
    cols=3 if alternative else 2
    fig, axes=plt.subplots(1,cols,figsize=(4*cols,5.4),layout="constrained",facecolor="#fbf7ef")
    axes[0].imshow(Image.open(folder/"approved_reference.png"))
    axes[0].set_title("Selected reference")
    axes[0].axis("off")
    cookie(axes[1],design);bounds_for(axes[1],base)
    axes[1].set_title(f"Proposed artwork · {width:.1f} × {height:g} mm" if not alternative else f"Gold cutouts · {width:.1f} × {height:g} mm")
    if alternative:
        cookie(axes[2],alternative);bounds_for(axes[2],base)
        axes[2].set_title("Stamped-red option · for comparison")
    fig.savefig(out/"design-review.png",dpi=160)
    plt.close(fig)

    count=len(overlays)+1
    fig, axes=plt.subplots(1,count,figsize=(max(9,count*2),4),layout="constrained",facecolor="#fbf7ef")
    draw(axes[0],base,GOLD)
    bounds_for(axes[0],base)
    axes[0].set_title("Golden base")
    for ax,(name,region),measurement in zip(axes[1:],overlays,metrics):
        draw(ax,region,RED)
        bounds_for(ax,region)
        ax.set_title(name.replace(" with ","\nwith ")+f'\n{measurement["width_mm"]:.1f} × {measurement["height_mm"]:.1f} mm',fontsize=10)
    fig.savefig(out/"dough-components.png",dpi=150)
    plt.close(fig)
    print(slug,round(width,2),height,len(overlays),flush=True)


def main():
    # Verify the in-project assets match the handoff before working from them.
    source=Path.home()/"Downloads/santa_nutcracker_design_handoff.zip"
    if source.is_file():
        with ZipFile(source) as archive:
            for slug,spec in [("santa-head-v01","santa_head_design_spec.md"),("nutcracker-full-v01","nutcracker_full_design_spec.md")]:
                for name in ("approved_reference.png",spec):
                    assert (ROOT/slug/name).read_bytes()==archive.read(f"santa_nutcracker_design_handoff/{slug}/{name}")
    export(santa(),None,"santa-head-v01",60)
    faithful,alternative=nutcracker()
    export(faithful,alternative,"nutcracker-full-v01",85)


if __name__ == "__main__":
    main()












