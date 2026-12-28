# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
from studio import *
import json

def grid(name,points,indices,colors):
    geom=D.meshes.new(name)
    points=points.reshape(-1,3);indices=indices.astype('i')
    n=len(points);f,a=indices.shape
    geom.vertices.add(n);geom.vertices.foreach_set('co',points.ravel().astype('f'))
    geom.loops.add(f*a);geom.loops.foreach_set('vertex_index',indices.ravel())
    geom.polygons.add(f);geom.polygons.foreach_set('loop_start',np.arange(f,dtype='i')*a)
    at=geom.color_attributes.new(name='Color',domain='POINT',type='FLOAT_COLOR')
    at.data.foreach_set('color',np.column_stack((colors.reshape(-1,3),np.ones(n))).astype('f').ravel())
    geom.materials.append(mat('沙盘·远景','ffffff',.94,.72,.25,0,.47,vertex=True))
    geom.update();geom.polygons.foreach_set('use_smooth',np.ones(f,dtype=bool))
    link_obj(geom,name)

def panorama(g,A,b,p):
    data=np.load(WORK/'terrain.npz')
    T=data['xyz'];H,W,_=T.shape
    K=np.arange(H*W).reshape(H,W)[:-1,:-1].ravel()
    grid('三园 | 地势',T,np.stack((K,K+W,K+W+1,K+1),axis=-1),data['rgb'])
    positions=data['trees'];rng=np.random.default_rng(747)
    # At this scale, tree crowns form clusters of contiguous canopies.
    n=len(positions)
    dirs=np.array([(sin(j*pi/5)*cos(i*pi/3),sin(j*pi/5)*sin(i*pi/3),-cos(j*pi/5)) for j in range(6) for i in range(6)])
    cc=np.array([(k+i,k+(i+1)%6,k+(i+1)%6+6,k+i+6) for k in range(0,30,6) for i in range(6)])
    tri=(cc[None,:,:]+np.arange(n)[:,None,None]*len(dirs)).reshape(-1,4)
    h=rng.uniform(4.2,13.3,(n,1,1))
    xyz=positions[:,None,:]+h*(np.array([0,0,.43])+dirs[None]*np.array([.57,.56,.72])*rng.uniform(.71,1.23,(n,len(dirs),1)))
    base=rng.choice([[.035,.076,.033],[.062,.105,.029],[.105,.126,.041],[.047,.093,.06],[.153,.148,.046]],n)
    grid('三园 | 林冠',xyz,tri,base[:,None,:]*rng.uniform(.72,1.48,(n,len(dirs),1)))
    src=json.loads((WORK/'plan.json').read_text())
    def loc(x,y):return ((x-378)*3.65,(262-y)*3.65)
    for outline in src['bounds']:
        for v,w in zip(outline,outline[1:]+outline[:1]):
            x,y=loc(*v);X,Y=loc(*w)
            l=sqrt((x-X)**2+(y-Y)**2);a=atan2(Y-y,X-x)
            for m,z,d,h1 in (('red',4.13,2.11,7.41),('tile',8.1,3.26,1.16)):
                b.box(m,(x+X)/2,(y+Y)/2,z,l,d,h1,a)
    for i,(xx,yy) in enumerate(src['buildings']):
        x,y=loc(xx,yy);s=g.r(.72,1.24)
        b.box('stone',x,y,2.76,60*s,49*s,.21)
        A.hall(x,y+11,2.89,32,11,6,7,'tower' if i%5==0 else 'hall','amber' if i in (26,27) else 'tile',quality=0)
        if i%3!=2:A.hall(x,y-16,2.89,17,6,3.71,5,quality=0)
        for side in (-1,1):
            A.hall(x+24*s*side,y-4,2.91,25,7,4.24,5,angle=pi/2*side,quality=0)
            if i%3:
                A.hall(x+12*side,y-16,2.88,14,3,3,4,'gallery',quality=0)
        if i%3==2:A.hall(x-7,y-16,2.83,8,8,4.11,1,'kiosk',quality=0)
    for k,(x,y) in enumerate(((400,187),(387,181),(412,194),(533,164),(572,325))):
        u,v=loc(x,y)
        A.hall(u,v,2.82,25 if k in (0,3) else 10,12,5.55,3,'tower' if k==3 else 'kiosk' if k in (1,2) else 'hall','green' if k!=3 else 'amber',quality=0)
    for x,y,X,Y in [(395,186,389,182),(406,191,412,194),(199,320,192,297),(248,297,263,295),(178,265,193,242),(215,252,215,232),(258,265,263,236),(525,228,529,211),(475,369,466,389),(607,224,618,237)]:
        a=loc(x,y);c=loc(X,Y);l=np.hypot(c[0]-a[0],c[1]-a[1])
        b.box('stone',(c[0]+a[0])/2,(c[1]+a[1])/2,3.4,l,5,1.85,atan2(c[1]-a[1],c[0]-a[0]))
