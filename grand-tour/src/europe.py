# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Western garden elements after the palace copperplate series."""
from studio import *
def buildings(i,g,b,p):
    for k,c in dict(jasper='39716e',ivory='f2e3c8',aqua='8eb7ad',glass='355265',stucco='dec89e',patina='584a2f').items():
        p[k]=mat(k,c,.22 if k=='glass' else .48,8,.002 if k=='glass' else .015,.19 if k=='glass' else 0,.23)
    def drum(x,y,z,R,h,m='ivory',n=20,r2=None):
        b.rod(m,(x,y,z),(x,y,z+h),R,n,r2)
    def column(x,y,z,h,r):
        for a,t,j in [(0,.14,1.43),(.14,.11,1.18),(.25,h-.57,.93),(h-.33,.12,1.13),(h-.22,.13,1.39),(h-.09,.09,1.63)]:
            drum(x,y,z+a,r*j,t,'ivory',24)
        for k in range(12):
            a=tau*k/12
            drum(x+.918*r*cos(a),y+.918*r*sin(a),z+.32,r*.078,h-.78,'ivory',6)
        for j in [.13,.21,h-.32,h-.18]:drum(x,y,z+j,r*1.365,.051,'stone',24)
    def arc(x,y,z,w,m,depth=.16):
        def pt(a):return(x+w*cos(a),y,z+w*sin(a))
        for j in range(24):b.rod(m,pt(pi*j/24),pt(pi*(j+1)/24),depth,7)
    def rail(x,y,z,w):
        for k in range(round(w/.52)+1):
            X=x-w*.5+k*w/round(w/.52);drum(X,y,z,.111,.84)
            drum(X,y,z+.21,.16,.25,'stone',9,.07)
        for h in [.06,.87]:b.box('ivory',x,y,z+h,w,.43,.17)
    def swirl(x,y,z,w):
        for sign in [-1,1]:
            def pt(t):
                r=(.58-.068*t)*w
                return (x+sign*w*.51+sign*r*cos(t+pi),y,z+r*sin(t+pi))
            for j in range(23):b.rod('ivory',pt(j*.33),pt(j*.33+.33),.048*w,6)
        b.rod('gold',(x,y,z-.31*w),(x,y,z+.31*w),.158*w,10,.044)
    def facade(x,y,z,n,h,c,roof=True):
        w=n*3.6
        b.box(c,x,y+3,z+h/2,w,6,h)
        for a in [0,h/2,h]:
            for t,d in [(.05,.28),(.28,.47),(.42,.27)]:
                b.box('ivory',x,y+3,z+a+t,w+2*d,6+2*d,.13)
        for story in [h*.5,h]:
            for k in range(n*12):
                b.box('ivory',x-w/2+.15+.3*k,y-.31,z+story-.067,.17,.34,.199)
        for j in range(n):
            X=x+(j+.5-n/2)*3.6
            for H in [z,z+h/2]:
                b.box('glass',X,y-.04,H+h*.27,1.98,.13,h*.33)
                for v in [-1,0,1]:
                    b.box('aqua',X+v*.49,y-.14,H+h*.27,.038,.08,h*.33)
                    b.box('aqua',X,y-.14,H+h*(.27+.09*v),2,.08,.044)
                for v in [-1,1]:
                    b.box('ivory',X+v*1.04,y-.17,H+h*.27,.13,.3,h*.355)
                    b.box('ivory',X,y-.21,H+h*(.27+.17*v),2.32,.46,.13)
                b.box('ivory',X,y-.285,H+h*.095,2.51,.47,.113)
                for side in [-1,1]:
                    b.box('stone',X+side*.91,y-.178,H+h*.27,.05,.187,h*.345)
                    for k in range(4):
                        b.box('ivory',X+side*1.089,y-.266,H+h*(.123+.096*k),.278,.173,.18)
                if H>z:arc(X,y-.3,H+h*.44,1.045,'ivory',.109)
            b.box('ivory',X,y-.347,z+h*.934,.31,.33,.26)
            for side in [-1,1]:
                for l in range(8):
                    a=(l+.5)*pi/8
                    b.rod('ivory',(X+side*.99*cos(a),y-.305,z+h*.94+.99*sin(a)),(X+side*1.18*cos(a),y-.305,z+h*.94+1.18*sin(a)),.055,8,.09)
            swirl(X,y-.38,z+h*.978,.72)
            for ss in [-1,1]:
                for jj in [-1,1]:b.rod('ivory',(X+jj*1.38,y-.26,z+h*.5),(X+jj*1.04,y-.29,z+h*.5+ss*.29),.069,6)
            if not j:column(X-1.8,y-.44,z,h,.28)
            column(X+1.8,y-.44,z,h,.28)
        for k in range(n*9):
            drum(x-w*.5+(k+.5)*w/(n*9),y-.57,z+h+.34,.049,.112,'ivory',8,.071)
        rail(x,y-.32,z+h+.49,w)
        if roof:
            for side in [-1,1]:
                for j in range(2):
                    a=z+h+.41+1.47*j;v=3.44-j*1.06
                    b.quad('jasper',(x-w/2,y+3+v*side,a),(x+w/2,y+3+v*side,a),(x+w/2-.63,y+3+(v-1.06)*side,a+1.48),(x-w/2+.63,y+3+(v-1.06)*side,a+1.48))
                b.box('ivory',x,y+3,z+h+3.37,w,2.7,.21)
        for X in (x-w/2,x+w/2):
            drum(X,y-.24,z+h+.4,.33,1.5)
            drum(X,y-.24,z+h+1.94,.43,.72,'gold',12,.12)
    def gazebo(x,y,z,R,h,dbl=False):
        drum(x,y,z,R+.35,.35,'stone',8)
        for j in range(8):
            u=tau*j/8
            column(x+R*cos(u),y+R*sin(u),z+.33,h,.24)
        for k in range(1+int(dbl)):
            Z=z+h+.32+k*2.66;r=R+.6-k*.83
            if k:drum(x,y,Z-1.47,r-.4,1.56,'aqua',8)
            drum(x,y,Z,r,.39,'ivory',8);drum(x,y,Z+.39,r,1.38,'jasper',8,r*.6)
            drum(x,y,Z+1.74,.64*r,.15,'ivory',8)
            drum(x,y,Z+1.88,.62*r,1.78,'lapis',8,.23)
            drum(x,y,Z+3.61,.29,.89,'gold',10,.05)
    b.box('grass',0,0,-2.79,209,198,5.44)
    b.box('stone',0,0,-.23,96,91,.41)
    if i!=56:
        for j in range(35):
            for k in range(35):
                b.box('stone' if (k*3+j)%9 else 'plinth',2.032*(k-17)+.91*(j%2),1.44*(j-25),-.044+g.r(0,.004),2.018,1.431,.108)
    for side in [-1,1]:
        if i in [49,53,54,55]:
            for sign in [1,-1]:
                xx=side*(15+sign*2.35)
                b.box('moss',xx,-16,.35,1.3,9,.76)
                for k in range(9):
                    g.tree(xx,-20+k,.67,1.6,'shrub')
                    for k1 in range(10):
                        x0=xx+g.r(-.45,.45);y0=-20+k+g.r(-.5,.5)
                        drum(x0,y0,g.r(1.43,1.84),.093,.139,g.rng.choice(['peony','cream','rose']),7,.129)
        g.grove(side*39,-2,0,7,32,52,12)
        for j in range(8):
            b.box('moss',side*27,-32+8*j,.23,8.9,6.1,.57)
            g.tree(side*27,-32+8*j,.42,3.6,'shrub')
    g.grove(0,32,0,42,7,88,16)
    if i==49:
        facade(0,5,0,5,8.32,'aqua');arc(0,4.47,8.63,2,'ivory')
        for s in [-1,1]:
            for j in range(11):
                a=j*pi/20;x=s*(9.4+11.22*sin(a));y=-5.15+10.1*cos(a)
                column(x,y,0,4.77,.24);column(x-s*2.4*sin(a),y-2.4*cos(a),0,4.77,.23)
                b.box('ivory',x-s*1.21*sin(a),y-1.2*cos(a),4.84,2.23,3.21,.36,-s*a)
                b.box('jasper',x-s*1.21*sin(a),y-1.2*cos(a),5.36,2.18,3.01,.71,-s*a)
            gazebo(s*19.54,-9,0,3.68,4.6)
    if i in [49,53]:
        R=8.47 if i==49 else 9.73
        for j in range(96):
            a=tau*j/96;b.box('ivory',R*cos(a),-12+R*sin(a),.28+.003*(j%2),1.14,.74,.67,a)
        drum(0,-12,.23,1.51,.64,'stone')
        if i==49:
            drum(0,-12,.7,.67,2.02,'ivory',18,.35)
            for s in [-1,1]:b.rod('ivory',(0,-12,2.59),(s*.66,-12,3.34),.19,8,.41)
            for j in range(10):
                a=tau*j/10;x=6*cos(a);y=-12+6*sin(a)
                drum(x,y,.14,.49,.74,'stone');drum(x,y,.86,.32,.34,'patina',12,.17)
                drum(x,y,1.17,.101,.31,'patina',10,.138)
                b.rod('patina',(x,y,1.42),(x-.23*cos(a),y-.23*sin(a),1.47),.133,12,.053)
                for t in [-1,1]:
                    b.rod('patina',(x+.21*t*sin(a),y-.21*t*cos(a),1),(x+.48*cos(a),y+.48*sin(a),1.24),.119,9,.017)
        else:
            b.box('ivory',0,7,2.38,40,13,4.86)
            facade(0,3,4.87,7,8.83,'lime',False)
            for x in (-15.5,15.5):facade(x,4.1,4.84,2,9.77,'stucco',False)
            b.box('stone',0,-.21,3.16,11.3,1.76,6.36)
            for x in [-5,-3.6,3.6,5]:column(x,-1.4,.04,7.03,.49)
            arc(0,-1.07,4.47,3.54,'ivory',.62);arc(0,-1.21,4.47,2.37,'aqua',.32)
            for j in range(3):
                arc(0,-1.62,3.62,1.5+j*.24,'ivory',.084)
            for x in (-4.16,4.16):
                swirl(x,-1.97,7.54,1.3);drum(x,-1.4,7.21,.42,1.21,'gold',12,.13)
            for x in [-12,12]:
                column(x,-4,.16,4.65,.46)
                drum(x,-4,4.79,1.84,.61,'ivory',18,.99)
                for k in range(21):b.box('stone',x,-.21-.31*k,2.36-.114*k,5.5,.32,4.8-.228*k)
            for x in [-12,12]:
                for k in range(6):
                    drum(x,-4,5.33+k*.21,1.41-k*.15,.14,'stone' if k%2==0 else 'ivory',32)
            # Bronze dogs face inward. The central stag is upright.
            for j in range(11):
                a=tau*j/10;X=7.42*cos(a) if j<10 else 0;Y=-12+7.42*sin(a) if j<10 else -12
                s=.52 if j<10 else .97;Z=1.24 if j<10 else 1.93
                drum(X,Y,.14,1.05*s,.71,'stone')
                v=Batch(p)
                def sculpt(a,b,r,R=None,mat='patina'):
                    v.rod(mat,(a[0]*s,a[1]*s,a[2]*s),(b[0]*s,b[1]*s,b[2]*s),r*s,12,(R if R!=None else r)*s)
                for k in range(7):
                    x=-.73+.2*k
                    sculpt((x,0,.04),(x+.2,0,.04),.246+.087*cos(5*x+2),.246+.087*cos(5*x+3))
                for u in [-1,1]:
                    for h in [-1,1]:
                        L=(.85-Z)/s
                        sculpt((.51*u,.13*h,0),(.49*u+.103*h,.14*h,.46*L),.139,.067)
                        sculpt((.49*u+.103*h,.14*h,.46*L),(.64*u+.13*h,.17*h,L),.065,.042)
                        sculpt((.64*u+.13*h,.17*h,L),(.64*u+.13*h+.13,.17*h,L),.071)
                    if j==10:
                        for k in range(4):
                            sculpt((.68-.18*k,u*(.14+.13*k),1.03+.19*k),(.50-.18*k,u*(.27+.13*k),1.22+.19*k),.055-k*.01,.046-k*.01,'gold')
                            sculpt((.68-.18*k,u*(.14+.13*k),1.03+.19*k),(.79-.18*k,u*(.18+.13*k),1.38+.19*k),.042,.01,'gold')
                    sculpt((.71,u*.08,.93),(.58,u*.23,1.18),.086,.021)
                sculpt((.44,0,.05),(.65,0,.85),.273,.141)
                sculpt((.53,0,.86),(.81,0,.89),.135,.178)
                sculpt((.81,0,.89),(1.03,0,.85),.173,.078)
                if j<10:
                    sculpt((-.64,0,.16),(-1.04,0,.35),.087,.056)
                    sculpt((-1.04,0,.35),(-1.27,0,.66),.056,.023)
                v.finish('逐鹿 · 铜像',(X,Y,Z),a+pi if j<10 else 0)
    if i==50:
        # Alternating breaks in the rings leave a connected route to the centre.
        for j in range(5):
            R=7+j*3.1
            for k in range(4):
                a=k*pi/2
                for sign in [-1,1]:
                    x=R*cos(a)-sign*(R*.5+1)*sin(a);y=R*sin(a)+sign*(R*.5+1)*cos(a)
                    b.box('stucco',x,y,.92,R-1.6,1,1.91,a+pi/2)
                    b.box('ivory',x,y,1.91+k*.003,R-1.51,1.14,.19,a+pi/2)
                for t in [-.65,.31]:
                    if j==4:continue
                    t+=.17*(j%2);x=(R+1.52)*cos(a)-t*R*sin(a);y=(R+1.52)*sin(a)+t*R*cos(a)
                    b.box('stucco',x,y,.9,3.21,1,1.9,a);b.box('ivory',x,y,1.928,3.24,1.12,.17,a)
        gazebo(0,0,0,3.87,4.12)
    if i==54:
        for j in range(-3,4):
            a=j*.29;X=12*sin(a);Y=12*cos(a)
            b.box('ivory',X,Y,2.76,3.53,.87,5.58,-a)
            b.box('stone',X,Y-.45,2.66,2.85,.16,3.99,-a)
            for t in range(4):swirl(X,Y-.98,1.22+t*.99,.96)
            b.box('ivory',X,Y,5.63,3.72,1.26,.36,-a)
            drum(X,Y,5.78,.33,.69,'gold',12,.05)
        b.box('white',0,5,.39,9.8,6.4,.84)
        b.box('ivory',0,5,1.2,3.5,1.59,.86);b.box('ivory',0,5.67,2.04,3.47,.24,1.56)
        for sx in (-1,1):
            b.box('ivory',sx*1.67,4.94,1.8,.28,1.72,.72)
            drum(sx*1.67,4.19,1.91,.156,.53,'bronze')
            for k in range(6) if sx==1 else []:
                b.box('ivory',0,1.79-k*.36,.36-.064*k,5.51,.36,.75-k*.13)
        for s in [-1,1]:
            column(s*9,2,0,7,.47);drum(s*9,2,7,.56,.94,'gold',12,.21)
    if i==55:
        facade(0,1,0,3,9.5,'aqua',False)
        for a in [-1,1]:
            rail(8*a,0,0,5.43);column(a*10.6,0,0,3,.25)
            g.tree(a*11,4,0,10,'pine',True)
        arc(0,.47,10.1,2,'ivory',.25);swirl(0,.49,11.1,1.06)
        rail(0,.04,4.53,4.16)
        for j in range(5):b.box('ivory',0,-.14-j*.36,.28-j*.062,5.45,.358,.56-j*.124)
    if i==56:
        for j in range(23):
            drum(0,0,j*.33,21.2-j*.69,.34,'grass',96,20.49-j*.69)
            b.box('stone',0,-21+j*.7,.16+j*.33,3.7,1.14,.35)
        gazebo(0,0,7.57,4.56,4.56,True)
        for j in range(510):
            a=g.r(0,tau);R=g.r(6.71,21.47)
            if sin(a)<-.7 and abs(R*cos(a))<2.77:continue
            z=(21-R)*.475
            if j%4:g.rock(R*cos(a),R*sin(a),z,g.r(.6,1.94))
            else:g.tree(R*cos(a),R*sin(a),z-.15,g.r(.7,2.31),'shrub')
        for j in range(32):
            a=j*tau/32
            if sin(a)>-.88:g.tree(16*cos(a),16*sin(a),2.5,g.r(3,8),'shrub')
