import numpy as np, trimesh, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
import hauptplatine_gehaeuse as G
from zrender import render
C = matplotlib.colors.to_rgb
def L(n): return trimesh.load(f'stl/{n}.stl')
def bx(x0,x1,y0,y1,z0,z1):
    m=trimesh.creation.box(extents=[x1-x0,y1-y0,z1-z0]); m.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); return m
def pb(x0,y0,x1,y1,h,col):   # Bauteil in Platinenkoordinaten
    return (bx(x0,x1,66-y1,66-y0,G.Z_PCB,G.Z_PCB+h),col)
R=trimesh.transformations.rotation_matrix(-np.pi/2,[1,0,0])
def scene(lid=True, ex=0):
    out=[]
    def add(m,col,dz=0):
        m=m.copy(); m.apply_translation([0,0,dz]); m.apply_transform(R); out.append((m,C(col)))
    add(L('hp_wanne'),'#1c1c1c')
    add(bx(0,70,0,66,G.STANDOFF,G.Z_PCB),'#b03a2e',0.5*ex)
    for m,col in [pb(0.5,30.8,18.5,46.1,12.7,'#9a9a9a'),pb(7,3.2,25,23.2,3.2,'#c9c9c9'),pb(124.7-100,57.3,35.3,66.5,3.2,'#c9c9c9'),
                  pb(36.8,56,48.5,64.6,10.4,'#222222'),pb(55,55,66,65.5,10,'#2e7d32'),pb(0.8,58.9,11,64.7,7,'#f1ead0'),
                  pb(12.8,58.9,23,64.7,7,'#f1ead0'),pb(63.2,8.5,69.2,21.5,7,'#f1ead0'),pb(63.2,36.7,69.2,49.8,7,'#f1ead0'),
                  pb(53.5,23.5,60.5,30.5,8,'#444a55')]:
        add(m,col,0.5*ex)
    if lid: add(L('hp_deckel'),'#262626',ex)
    return out
views=[('Geschlossen, von unten vorne',scene(),20,32),('Offen',scene(lid=False),20,48),('Explosionsansicht',scene(ex=30),-35,25)]
fig,axs=plt.subplots(1,3,figsize=(15,7),dpi=110)
for ax,(t,sc,az,el) in zip(axs,views):
    ax.imshow(render(sc,az,el,size=760)); ax.set_title(t,fontsize=13); ax.axis('off')
plt.tight_layout(); plt.savefig('vorschau_hauptplatine_gehaeuse.png',bbox_inches='tight',facecolor='white')
