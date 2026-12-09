"""Render a colour impression using the exported food-contact triangles."""
from pathlib import Path
import numpy as np,trimesh
from matplotlib.tri import Triangulation,LinearTriInterpolator
from scipy.ndimage import gaussian_filter
import matplotlib.pyplot as plt
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parent
out=root/'releases/01-original'
def load(name):return trimesh.load_mesh(out/(name+'.stl'))
s=load('embosser')
faces=s.faces[(s.face_normals[:,2]>.001)&(s.triangles[:,:,2].min(axis=1)>12)]
tri=Triangulation(*s.vertices[:,:2].T,triangles=faces)
main=load('main')
def opening(m):
    from shapely import build_area,multilinestrings,Polygon
    lines=trimesh.intersections.mesh_plane(m,[0,0,1],[0,0,1])
    return Polygon(build_area(multilinestrings(np.round(lines[:,:,:2],7))).interiors[0])
c=opening(main)
x,y,X,Y=c.bounds
xx,yy=np.meshgrid(np.arange(x-.6,X+.6,.05),np.arange(y-.6,Y+.6,.05))
h=LinearTriInterpolator(tri,18-s.vertices[:,2])(xx,yy).filled(4.35)
dy,dx=np.gradient(gaussian_filter(h,1.4),.05)
light=np.clip((1+.48*dx+.65*dy)/np.sqrt(1+dx*dx+dy*dy),.52,1.3)
from shapely import contains_xy
mask=contains_xy(c,xx,yy)
color=np.zeros((*xx.shape,3))+[141,163,79]
for n,rgb in [('star',[244,196,92]),('pot',[201,135,71])]:color[contains_xy(opening(load(n)),xx,yy)]=rgb
rgb=np.where(mask[:,:,None],color*light[:,:,None],255).clip(0,255).astype('uint8')
fig,axs=plt.subplots(1,2,figsize=(8,5))
axs[0].imshow(Image.open(root/'inputs/matcha_christmas_tree_pot_cookie.png'));axs[0].set_title('Concept')
axs[1].imshow(rgb);axs[1].set_title('Predicted impression')
for a in axs:a.axis('off')
fig.tight_layout();fig.savefig(out/'impression.png',dpi=180)
