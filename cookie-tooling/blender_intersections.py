"""Run inside Blender in background mode. Check STL triangle pairs via Blender's BVH."""
import json
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree

folder, target = map(Path,sys.argv[sys.argv.index("--")+1:])
results = {}
for file in sorted(folder.glob("*.stl")):
    bpy.ops.wm.stl_import(filepath=str(file))
    obj = bpy.context.selected_objects[0]
    vertices = [v.co.copy() for v in obj.data.vertices]
    triangles = [tuple(p.vertices) for p in obj.data.polygons]
    tree = BVHTree.FromPolygons(vertices,triangles,all_triangles=True)
    pairs = {(a,b) for a,b in tree.overlap(tree) if a<b and set(triangles[a]).isdisjoint(triangles[b])}
    results[file.stem] = len(pairs)
    bpy.data.objects.remove(obj,do_unlink=True)
target.write_text(json.dumps(results))
