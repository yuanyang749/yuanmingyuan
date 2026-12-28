# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Front elevations. Dimensions follow the source bays, extra mouldings are interpretive."""
from math import sin,cos,tau,pi
import numpy as np
import bpy
from joinery import Mesh,cheek,leaf,materials
from architecture import halls

def place(parts, parent, pos, scale):
    for obj in parts:
        if obj.parent:
            obj=obj.copy()
            bpy.context.scene.collection.objects.link(obj)
        obj.parent=parent
        obj.location=pos
        obj.scale=scale

def front(ob,w,d,z,t,n,bare,rich,leaves,braces):
    H=t-z; R=min(.27,H*.045)
    Y=-d/2; face=Y+min(1.06,.14*d)
    span=w/n
    columns=Mesh(); frame=Mesh()
    for j in range(n+1):
        x=j*span-w/2
        # Slight entasis, stone drum over a square plinth, copper foot.
        columns.lathe('朱漆 · 大柱',x,Y,z,[(.185,R),(.38,R*1.008),(.35*H,R),(.68*H,.964*R),(.87*H,.931*R),(H,R*.91)],48)
        frame.box('plinth',x,Y,z+.054,R*3.28,R*3.28,.108)
        columns.lathe('stone',x,Y,z,[(.095,1.61*R),(.12,R*1.59),(.132,1.43*R),(.168,1.41*R),(.176,1.49*R),(.193,1.52*R),(.212,1.48*R),(.239,1.31*R),(.28,1.23*R),(.294,1.27*R),(.32,1.27*R),(.328,.92*R)],36)
        for zz,mat,rr in ((.326,'古铜',1.086),(.36,'鎏金铜',1.028),(.818*H,'描金',.983),(.833*H,'退晕青',.99),(.844*H,'描金',1.01)):
            columns.lathe(mat,x,Y,z+zz,[(0,R*.921),(.004,rr*R),(.019,rr*R),(.026,R*.921)],36)
        for side in [-1,1]:
            if (j==0 and side<0) or (j==n and side>0):continue
            k=min(span*.274,H*.254)
            if k>.35:place(braces,ob,(x,Y,t-.152*H),(side*k,k,k))
    if not bare:
        # The front central bay of Zhengda Guangming is open to the tablet.
        for j in range(n):
            x=j*span-w/2
            a=max(x,-w/2+face-Y);b=min(x+span,w/2-face+Y)

            frame.box('暗缝',(a+b)/2,face+.258,z+.449*H,b-a,.124,.91*H)
            for zz,th,m in [(.026,.052,'檀红 · 横纹'),(.832,.047,'檀红 · 横纹'),(.865,.023,'楣红')]:
                frame.box(m,(a+b)/2,face-.026,z+zz*H,b-a,.27,H*th)
            for xx in [a+.037,b-.037]:
                frame.box('楣红',xx,face,z+.43*H,.074,.339,.86*H)
                frame.box('棂边',xx,face-.173,z+.43*H,.034,.021,.84*H)
                frame.box('描金',xx,face-.185,z+.43*H,.004,.004,.80*H)
            size=b-a-.15
            cnt=2 if size<2.63 else 4
            dx=size/cnt
            k=(rich,dx>.967)
            if k not in leaves:leaves[k]=leaf(1.095 if k[1] else .872,rich)
            scale=(dx-.006)/(1.095 if k[1] else .872)
            for l in range(cnt):
                place(leaves[k],ob,(a+.075+dx*(l+.5),face,z+H*.578),(scale*(-1 if l%2 else 1),1,H*.222))
    columns.finish('檐柱 · 收分、柱础与铜箍').parent=ob
    frame.finish('槛框 · 分间与石作',bevel=.004).parent=ob

def eave(ob,w,d,t,e,tile,peak):
    A=w/2+e; Y=-d/2-e; n=round(A*2/.226)
    b=Mesh()
    def height(x):return t+.463+e*(.52 if peak else .29)*abs(x/A)**8
    for j in range(n):
        x=(j+.5)*2*A/n-A; z=height(x)
        b.lathe(tile,x,Y,z,[(.031,.081),(.049,.085),(.067,.082),(.075,.072),(.075,.066),(.061,.06)],28,True)
        for a in np.arange(6)*tau/6:
            b.cord(tile,[(x+r*cos(a),Y-.077-.004*sin(u*pi/4),z+r*sin(a)) for u,r in enumerate((.018,.031,.046,.053,.062))],[.004,.009,.011,.008,.002],7)
        # Pendant drip centred between the circular tile ends.
        if j<n-1:
            X=x+A/n; Z=height(X)-.043
            outline=[(-.110,.017),(.110,.017),(.096,-.044),(.039,-.078),(0,-.117),(-.039,-.078),(-.096,-.044)]
            vs=[(X+u,Y+y,Z+v) for y in (-.037,.029) for u,v in outline]
            b.add(tile,vs,[tuple(reversed(range(7))),tuple(range(7,14))]+[(k,(k+1)%7,(k+1)%7+7,k+7) for k in range(7)])
            b.cord(tile,[(X+u*.77,Y-.042,Z+v*.76) for u,v in outline[1:]+outline[:1]],.006,6)
        if j%2==0:
            b.lathe('退晕青',x,Y,z-.254,[(-.233,.091),(-.04,.112),(-.014,.117),(.003,.108)],20,True)
            b.lathe('描金',x,Y,z-.254,[(.005,.111),(.013,.113),(.02,.105),(.019,.098)],24,True)
            for a in np.arange(6)*tau/6:
                b.disc('malachite',x+.060*cos(a),Y-.031,z-.254+.060*sin(a),.017,.012,10)
        # Thin blue and green fillets follow the lifted eave.
        for dz,mat in ((.139,'深靛'),(.188,'退晕青'),(.201,'描金')):
            b.cord(mat,[(v,Y-.005,height(v)-dz) for v in (x-A/n,x,x+A/n)],.005 if mat=='描金' else .021,7)
    b.finish('檐口 · 瓦当、滴水与椽头').parent=ob

def build(rich=True):
    materials()
    leaves={};braces=cheek()
    arms=None
    for ob,w,d,h,n,style,tile,q in halls:
        if not q:continue
        e=min(2.44,h*.342)
        if q==2:
            if not arms:arms=bracket()
            for W,D,Z,N in [(w,d,h,n)]+([(w*.766,d*.766,h*1.88+e*1.04,max(3,n-2))] if style=='tower' else []):
                count=N*max(2,round(W/N/1.23))
                for j in range(count+1):
                    place(arms,ob,((j/count-.5)*W,-D/2,Z),(min(1,W/count),1,1))
        bare=style in ('pavilion','gallery','kiosk')
        front(ob,w,d,min(.86,h*.13),h,n,bare,q==2 and rich,leaves,braces)
        if q==2 or style=='kiosk':eave(ob,w,d,h,e,tile,style=='kiosk')
        if style=='tower':
            z=h+1.04*e
            front(ob,.766*w,.766*d,z,z+.88*h,max(3,n-2),False,q==2,leaves,braces)
            eave(ob,.766*w,.766*d,z+.88*h,.92*e,tile,False)
        if style=='pavilion':
            front(ob,.766*w,.766*d,h+.62*e,h*1.52,n,True,False,leaves,braces)



def bracket():
    # Recessed lower edges and flared blocks on the three projecting arms.
    arms=Mesh();fittings=Mesh()
    for level in range(3):
        z=-.08+.154*level;d=.22+.17*level
        a=.19+.13*level
        y=-d-.15
        edge=[(0,-.091),(a-.14,-.091),(a-.121,-.087),(a-.092,-.064),(a-.067,-.016),(a-.05,.002),(a-.012,.014),(a,.036),(a,.072),(0,.072)]
        corners=edge+ [(-x,h) for x,h in edge[-2:0:-1]]
        n=len(corners)
        vs=[(x,y+v,z+h) for v in (0,.292) for x,h in corners]
        faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(k,k+n,(k+1)%n+n,(k+1)%n) for k in range(n)]
        arms.add(['退晕青','深靛','退晕青'][level],vs,faces)
        for s in (-1,1):
            fittings.cord('malachite',[(s*x,y-.006,z+h+.018) for x,h in edge[:-2]],.009,8)
            fittings.cord('描金',[(s*x,y-.009,z+h+.035) for x,h in edge[:-3]],.004,6)
            u=s*(a-.081)
            arms.box('深靛',u,y+.127,z+.102,.13,.211,.114)
            arms.box('退晕青',u,y+.127,z+.138,.151,.22,.042)
            arms.box('描金',u,y+.127,z+.145,.157,.229,.008)
        y=-.61-.205*level
        arms.box('楣红',0,(y-.04)/2,z+.018,.175,-y-.04,.149)
        arms.box('退晕青',0,y,z+.015,.178,.029,.154)
        arms.box('深靛',0,y-.018,z+.014,.151,.017,.133)
        for k in range(6):
            u=k*tau/6
            fittings.cord('malachite',[(r*cos(u),y-.027,z+.014+r*sin(u)) for r in (.009,.024,.042,.055)],(.005,.012,.01,.002),7)
        fittings.disc('描金',0,y-.03,z+.014,.016,.012,12)
        fittings.cord('描金',[(.058*cos(u),y-.028,z+.014+.058*sin(u)) for u in np.linspace(0,tau,29)],.003,7)
    return [arms.finish('斗栱 · 出跳栱臂与升斗',bevel=.0043),fittings.finish('斗栱 · 端面莲瓣与金线')]
