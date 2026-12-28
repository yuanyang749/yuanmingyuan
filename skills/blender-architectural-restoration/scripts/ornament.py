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
