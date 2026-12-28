# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Turn schematic plan curves into elevation samples in metres for the aerial view."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree

rng=np.random.default_rng(844)
src=json.loads(Path('work/plan.json').read_text())
m=1.07
w,h=round(1510*m),round(1210*m)
Y,X=np.mgrid[0:h,0:w]/m
X-=375
X+=.0035*(np.maximum(X-830,0)**2-np.maximum(-X-100,0)**2)
Y-=540
def inside(ring):
    mask=np.zeros_like(X,dtype=bool)
    for (x,y),(u,v) in zip(ring,ring[1:]+ring[:1]):
        if y!=v:mask^=((Y>=y)!=(Y>=v)) & (X<(Y-y)*(u-x)/(v-y)+x)
    return mask
def noise(s):
    a=gaussian_filter(rng.normal(size=(h,w)),s)
    return a/a.std()
park=sum(inside(ring) for ring in src['bounds'])>0
lakes=np.zeros_like(park)
for l in src['lakes']:lakes|=inside(l)
d=distance_transform_edt(~lakes)-distance_transform_edt(lakes)
for i,pts in enumerate(src['rivers']):
    f=CubicSpline(np.arange(len(pts)),pts)
    p=f(np.linspace(0,len(pts)-1,len(pts)*66))
    i0,j0=np.maximum(((p.min(0)+[375,540])*m-11).astype(int),0)
    i1,j1=np.minimum(((p.max(0)+[375,540])*m+11).astype(int),(w,h))
    ix=np.s_[j0:j1,i0:i1]
    U=cKDTree(p).query(np.stack([X[ix],Y[ix]],axis=-1))[0]
    d[ix]=np.minimum(d[ix],(U-2.53-1.1*np.sin(X[ix]*.18))*m)
d+=.69*noise(1.04)+noise(5.5)
d=np.maximum(d,1.6-distance_transform_edt(park))
courtyard=np.zeros_like(park)
for x,y in src['buildings']:
    ix=(abs(X-x)<11.2)&(abs(Y-y)<8.8)
    courtyard|=ix
d=np.maximum(d,4.-distance_transform_edt(~courtyard))
for x,y,a,b in ((400,187,10,8),(387,181,4,4),(412,194,4,4),(533,164,11,11),(572,325,5,5)):
    r=np.hypot((X-x)/a,(Y-y)/b)
    d=np.maximum(d,(1-r)*m*a)
    courtyard|=r<.83
coast=np.clip(.5+d*.18,0,1)
z=-1.7+coast*(4.25+np.clip(noise(10)*2.8+noise(26)*2,0,9.5)*np.clip(d*.15,0,1))
z=np.where(courtyard,2.7,z)
# Outside the garden walls use patchy cultivated land.
outside=distance_transform_edt(~park)
z[~park]=(3+np.maximum(.12,1.9+.32*noise(15)+.44*noise(55))*np.clip(outside*.083,0,26))[~park]
canopy=np.clip(noise(5)+.74,.04,1.7)*np.clip(.19*d,0,1)*np.clip(distance_transform_edt(~courtyard)*.3,0,1)
canopy*=np.where(park,1,.62)
H=gaussian_filter(z+canopy*(3.2+.9*noise(.77)),.58)
C=np.where(park[:,:,None],np.array([.192,.187,.087]),np.array([.153,.151,.065]))
C*=np.clip(1.+.11*noise(14)+.15*noise(2.7),.61,1.49)[:,:,None]
forest=(np.clip(.95+.35*noise(.8)+.33*noise(3),.43,2.)[:,:,None]*np.array([.058,.096,.029]))
u=np.clip(canopy*1.7,0,1)[:,:,None]
C=C*(1-u)+forest*u
C[courtyard]=[.306,.273,.201]
C[abs(d)<.9]=[.141,.123,.09]
idx=np.flatnonzero((rng.random((h,w))<(.109*park+.01*np.clip(1-outside*.004,.13,1))) & (d>1.51) & ~courtyard & (canopy>.08))
pos=np.stack(((X-378)*3.65,(262-Y)*3.65,H),axis=-1)
np.savez('work/terrain.npz',xyz=pos.astype('f'),rgb=C.astype('f'),trees=pos.reshape(-1,3)[idx].astype('f'))
print('Terrain',pos.shape,'trees',len(idx))
