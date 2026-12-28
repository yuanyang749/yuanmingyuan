# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Architectural polychromy and built-up mouldings, in local beam coordinates."""
from studio import *

def scrollwork(b,pt,x,depth,z,span,h,fine):
    # Paint is inlaid into the tie beam. Raised fillets catch the grazing light.
    def at(a,b1,d=0):
        return pt(x+a*span,depth+d,z+b1*h)
    def ribbon(m,curve,width,steps,d=.006):
        for j in range(steps+1):
            u=j/steps; a,v=curve(u)
            w=width*(.36+.64*sin(pi*u)**.54)
            edge=at(a,v-w,d),at(a,v+w,d)
            if j:b.quad(m,old[0],edge[0],edge[1],old[1])
            old=edge
    def roundel(c,m,r,d,n):
        o=at(c,0,d+.006)
        for j in range(n):
            a=tau*j/n
            p=lambda theta:at(c+r*h/span*cos(theta),r*sin(theta),d)
            b.push(m,[o,p(a),p(a+tau/n)],[(0,1,2)])
    for s in (-1,1):
        for a in (-1,1):
            def line(u):
                return s*(.018+.393*u),a*(.15+.17*sin(u*3*pi+.36))
            ribbon('gilt',line,.039,22)
            for j in range(3):
                t=.053+.117*j
                def leaf(u):
                    return s*(t+.116*u),a*(.13+.21*sin(u*2.56))
                ribbon('malachite' if j%2 else 'azurite',leaf,.093,10,.009)
                if fine:ribbon('pale',leaf,.012,10,.014)
            for jj in range(3):
                def stem(u):
                    theta=u*5.3;rad=.14*(1-.91*u)
                    return s*(.046+.103*jj+rad*h*cos(theta)/span),a*(.257+rad*sin(theta))
                ribbon('gilt',stem,.019,14,.0151)
            for i in range(2):
                dx=s*(.371+i*.037)
                b.rod('gilt',at(dx,-.4,.014),at(dx,.4,.014),.008,4)
        for k in range(2):
            c=s*(.13+.173*k)
            roundel(c,'gilt',.361,.018,16)
            roundel(c,'azurite' if k else 'vermilion',.29,.027,16)
            if fine:
                for j in range(6):
                    u=j*tau/6
                    def polar(r,angle):return at(c+r*h*cos(angle)/span,r*sin(angle),.038)
                    b.quad('pale',polar(.035,u),polar(.167,u-.39),polar(.25,u+.068),polar(.167,u+.39))
                roundel(c,'gilt',.078,.043,9)
    roundel(0,'gilt',.449,.019,24)
    roundel(0,'vermilion',.364,.027,24)
    for j in range(8):
        a=j*pi/4
        b.rod('gilt',at(0,0,.04),at(.271*h*cos(a)/span,.27*sin(a),.04),h*.062,5,h*.039)

def panel(b,pt,x,y,z,width,h):
    # A recessed heart and four corner spandrels on the lower panel.
    def p(u,v):return pt(x+u*width,y,z+h*v)
    for a in (-1,1):
        for s in (-1,1):
            for i in range(4):
                points=[(.333,.18),(.262,.18),(.262,.319),(.151,.319),(.151,.405)]
                b.rod('gilt',p(*[q*f for q,f in zip(points[i],(s,a))]),p(*[q*f for q,f in zip(points[i+1],(s,a))]),.011,5)
            b.rod('wood',p(.289*s,0),p(0,.386*a),.024,6)
            b.rod('gilt',p(.219*s,0),p(0,.291*a),.01,5)
    b.rod('gilt',pt(x,y-.012,z),pt(x,y+.038,z),.062,12,.041)

def pendant(b,tip,side,sign):
    v=V((sign,0,0) if side else (0,sign,0))
    p=tip-v*.039-V((0,0,.254))
    for mat1,r,h in [('gilt',.115,.037),('azurite',.088,.071),('pale',.038,.083)]:
        b.rod(mat1,p+v*(h-.023),p+v*h,r,8,r*.94)

def tablet(p,words,x,y,z):
    # All mouldings, letters and the backboard rotate together around the
    # crossbeam. The top leans towards the viewer on the south side.
    upright=words=='圓明園'
    width,height=(1.17,2.12) if upright else (3.69,1.16)
    angle=.163 if upright else .129
    root=link_obj(None,'匾额 · '+words,(x,y,z));root.rotation_euler.x=angle
    b=Batch(p)
    if '乌漆' not in p:
        p['紫檀']=mat('紫檀','2a120f',.41,13,.002,0,.66)
        p['乌漆']=mat('乌漆','120e0b',.30,16,.0008,.03,.31)
        p['金书']=mat('金书','f7c257',.27,12,.001,.53,.13)
        bs=next(n for n in p['金书'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Emission Color'].default_value=rgb('ffcb65')
        bs.inputs['Emission Strength'].default_value=.29
    b.box('wood',0,.042,0,width+.044,.161,height+.042)
    b.box('紫檀' if upright else '乌漆',0,-.059,0,width,.052,height)
    for edge,r,y0,material in [(0,.042,-.067,'wood'),(.033,.039,-.083,'gilt'),(.072,.044,-.091,'wine'),(.101,.015,-.101,'gilt'),(.121,.009,-.098,'gilt')]:
        for s in [-1,1]:
            b.box(material,s*(width/2-edge),y0,0,r,.045,height-2*edge+r)
            b.box(material,0,y0,s*(height/2-edge),width-2*edge,.045,r)
    for s in [-1,1]:
        for t in [-1,1]:
            dx=s*(width/2-.18);dz=t*(height/2-.18)
            for k in range(15):
                def spiral(j):
                    u=.456*j;r=.067*(1-j/18)
                    return dx+s*r*cos(u),-.105,dz+t*r*sin(u)
                b.rod('gilt',spiral(k),spiral(k+1),.007,6)
            b.rod('gilt',(dx,-.114,dz),(dx,-.139,dz),.023,10,.016)
        b.box('wood',width*.32*s,.13,.07,.089,.132,height*.96)
        b.rod('gilt',(s*width*.32,.14,height*.51),(s*width*.32,.36,height*.56),.039,9)
    if upright:
        # Nine carved scroll dragons, an interpretation of the recorded border.
        for s in [-1,1]:
            b.box('紫檀',s*(width*.5+.07),.006,0,.193,.186,height+.418)
            b.box('紫檀',0,.004,s*(height*.5+.094),width+.299,.189,.211)
        def dragon(cx,cz,rx,rz,l,phase):
            def point(u,v=0,y0=-.121):
                d=(u-.5)*l
                h=v+.042*sin(4*pi*u+phase)
                return V((cx+rx*d-rz*h,y0,cz+rz*d+rx*h))
            for i in range(60):
                t=i/60
                width0=.011+.025*t
                b.rod('wood',point(t),point((i+1)/60),width0,6)
                b.rod('ochre',point(t,.003,-.144),point((i+1)/60,.003,-.144),width0*.316,4)
                if i%4==0:
                    v0=.05 if i%8 else -.05
                    b.rod('wood',point(t),point(t-.037,v0),.013,5,.005)
            b.rod('wood',point(.935),point(1.),.056,9,.028)
            for s0 in (-1,1):
                b.rod('wood',point(.948),point(.861,s0*.062),.017,6,.004)
                b.rod('gilt',point(.972,s0*.019,-.172),point(.973,s0*.019,-.186),.009,6)
        for s in [-1,1]:
            for i in range(3):dragon(s*.648,(i-1)*.689,0,1,.637,i*1.7)
            dragon(s*.354,-1.163,-s,0,.636,.2)
        dragon(0,1.164,1,0,1.213,-.45)
    ob=b.finish('匾框与金线');ob.parent=root
    font=D.fonts.load(str(WORK/'tablet.ttf'))
    for j,word in enumerate(words):
        f=D.curves.new(word,'FONT');f.body=word;f.font=font
        f.align_x='CENTER';f.align_y='CENTER';f.size=.615 if upright else .767
        f.extrude=.018;f.bevel_depth=.004;f.bevel_resolution=2
        f.materials.append(p['金书'])
        pos=(0,-.101,(1-j)*.558) if upright else ((1.5-j)*.791,-.101,0)
        ob=link_obj(f,word,pos);ob.rotation_euler.x=pi/2;ob.parent=root
        C.view_layer.objects.active=ob;ob.select_set(True)
        bpy.ops.object.convert(target='MESH');ob.select_set(False)
    # Short tenons meet a beam spanning the central bay. The backboard has
    # physical support even in oblique views from the threshold.
    mount=Batch(p)
    if upright:
        top=z+height*.52
        mount.box('beam',x,y+.427,top,1.46,.391,.26)
        for s in [-1,1]:mount.box('wine',x+s*.396,y+.183,top-.021,.107,.51,.19)
    else:
        mount.box('wine',x,y+.16,z+.925,31.8,.39,.57)
        mount.box('gilt',x,y-.061,z+.726,31.85,.07,.038)
        for k in range(3):
            scrollwork(mount,lambda a,b,h:(a,y-b,h),x+4.862*(k-1),.051,z+.933,4.7,.511,True)
        for s in [-1,1]:
            mount.box('wood',x+s*1.18,y+.115,z+.601,.107,.497,.25)
            mount.rod('red',(x+s*2.431,y+.13,.89),(x+s*2.431,y+.13,6.53),.243,32)
            mount.rod('gilt',(x+s*2.431,y+.13,5.07),(x+s*2.431,y+.13,5.128),.253,32)
        mount.box('wine',x,2.48,3.23,10.91,.21,6.08)
        for j in range(-13,14):mount.box('wood',x+j*.39,2.303,3.19,.064,.118,5.69)
        for k in range(4):
            mount.box('gilt',0,2.18,1.51+k*.73,4.14,.102,.027)
        mount.box('wood',0,-1.18,1.03,4.11,4.1,.246)
        mount.box('gilt',0,-1.18,1.16,4.11,4.1,.044)
        mount.box('wine',0,-.39,1.635,2.31,1.2,.51)
        mount.box('ochre',0,-.39,1.923,2.44,1.24,.104)
        mount.box('wood',0,.19,2.31,2.37,.16,1.582)
        for a in (-1,1):
            mount.box('ochre',a*1.128,-.39,2.04,.114,1.28,.39)
            mount.box('gilt',a*1.128,-.39,2.27,.118,1.28,.06)
        for k in range(13):
            mount.box('gilt',(k-6)*.164,.098,2.48,.023,.064,1.05-.071*abs(k-6))
        lamp=D.lights.new('内檐反光','AREA');lamp.energy=130;lamp.shape='RECTANGLE';lamp.size=3.5;lamp.size_y=2.6;lamp.color=(1,.74,.46)
        l=link_obj(lamp,'明间反光',(-.74,-5.31,3.81));look(l,(0,y,3.53))
    mount.finish('明间 · 承匾梁架')
