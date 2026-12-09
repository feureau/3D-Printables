"""Orthographic rasterization with a depth buffer for thin and nested CAD walls."""
import numpy as np
from matplotlib.colors import to_rgb
from PIL import Image


def orthographic(meshes, colors, elev, azim, pixels=1500):
    el, az = np.radians([elev, azim])
    toward = np.array([np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el)])
    right = np.array([-np.sin(az), np.cos(az), 0.])
    up = np.cross(toward,right)
    basis = np.column_stack([right,-up,toward])
    points = [mesh.vertices@basis for mesh in meshes]
    lo = np.vstack(points).min(axis=0)
    hi = np.vstack(points).max(axis=0)
    scale = (pixels-16)/max((hi-lo)[:2])
    width,height = np.ceil((hi-lo)[:2]*scale+16).astype(int)
    depth = np.full((height,width),-np.inf)
    image = np.full((height,width,3),[250,248,244],dtype=np.uint8)
    light = -.42*right+.68*up+.62*toward
    for i,(mesh,vertices) in enumerate(zip(meshes,points)):
        vertices = (vertices-lo)*scale+8
        base = np.array(to_rgb(colors[i%len(colors)]))
        for face,normal in zip(mesh.faces,mesh.face_normals):
            if normal@toward<=1e-9:
                continue
            tri = vertices[face]
            left,top = np.floor(tri[:,:2].min(axis=0)).astype(int)
            end,bottom = np.ceil(tri[:,:2].max(axis=0)).astype(int)+1
            yy,xx = np.ogrid[top:bottom,left:end]
            a,b,c = tri
            dx,dy=xx-a[0],yy-a[1]
            ab,ac=b-a,c-a
            det=ab[0]*ac[1]-ac[0]*ab[1]
            if abs(det)<1e-10:
                continue
            u=(dx*ac[1]-dy*ac[0])/det
            v=(ab[0]*dy-ab[1]*dx)/det
            z=a[2]+u*ab[2]+v*ac[2]
            tile=depth[top:bottom,left:end]
            keep=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1.00000001)&(z>tile)
            tile[keep]=z[keep]
            shade=.60+.48*max(0.,normal@light)
            image[top:bottom,left:end][keep]=np.clip(255*base*shade,0,255)
    return Image.fromarray(image).resize((width//2,height//2),Image.Resampling.LANCZOS)
