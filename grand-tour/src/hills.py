# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Render four occluding ridge ranges in cylindrical coordinates, for the distant horizon."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter

# Two radians at the horizon. Store height projection, not the profile of a flat strip.
W,H,N=8192,1024,228
x=np.arange(W,dtype='f')/W
y=np.arange(N,dtype='f')[:,None]/(N-1)
cloud=np.zeros((H,W,4),'u1')
line=np.arange(H,dtype='f')[:,None]
cols=np.arange(W)
for layer in (3,2,1,0):
    rng=np.random.default_rng(744+673*layer)
    def field(n,warp=0):
        m=round(n*.18)+3
        grid=rng.standard_normal((m,n+4),dtype='f')
        a,b=np.broadcast_arrays(1+y*(m-3),1+(x+warp)*n)
        return map_coordinates(grid,(a,b),order=1 if n>350 else 3,mode='reflect')
    shift=field(7)*.014+field(22)*.004
    erosion=np.zeros_like(shift)
    for k,w in enumerate([.48,.26,.15,.082,.048,.029,.016,.009,.005]):
        rock=field(9*2**k,shift)
        erosion+=w*(.78-np.abs(rock))
    # A range is a sloping foothill with an irregular crest and eroded lateral spurs.
    ridge=.605+.123*field(6)
    spine=np.maximum(0,1.-np.abs(y-ridge)*1.75)
    forest=field([1870,2210,2640,3000][layer])
    peak=[.041,.076,.112,.153][layer]
    relief=peak*(.106+spine*.87+.334*erosion+.257*field(6)+.09*field(17))
    canopy=[.00245,.00117,.00059,.00028][layer]
    relief+=canopy*(.64*forest+.53*field(800))
    relief=relief*np.minimum(1.,(y+.01)*5.)-.035*np.maximum(0,1-y*8.)
    radial=.84+.38*y
    elevation=relief/radial
    dz,dx=np.gradient(gaussian_filter(relief,sigma=(1.26,2.45)),.38/N,2/W)
    dx/=radial
    light=(.56-dx*.74+dz*.29)/np.sqrt(1.+dx**2+dz**2)
    shade=np.clip(.61*light+.203+.237*erosion+.021*forest+.049*field(18),0,1)
    mist=np.clip([.161,.336,.523,.672][layer]+.082*y+.184*(1.-spine)+.036*field(9),0,.93)
    # March each azimuth front to back. Each new skyline only fills uncovered pixels.
    limit=np.maximum.accumulate(elevation*H/.246,axis=0)
    for left in range(0,W,128):
        right=left+128
        I=cols[left:right]
        j=np.stack([np.searchsorted(limit[:,i],line[:,0]) for i in I],axis=1)
        visible=j<N
        j=np.minimum(j,N-1)
        pix=cloud[:,left:right]
        for c,data in enumerate((shade,mist,np.clip(.55+.092*forest+erosion*.27,0,1))):
            values=np.clip(data[j,I]*255,0,255).astype('u1')
            np.copyto(pix[:,:,c],values,where=visible)
        pix[:,:,3][visible]=255
    print('range',layer,np.percentile(limit[-1],[4,50,96]),flush=True)
Path('work').mkdir(exist_ok=True)
cloud.tofile('work/hills.rgba')
