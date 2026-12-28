# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
from studio import *
from ornament import scrollwork,panel,pendant

halls=[]

class Carpenters:
    def __init__(self,pal):
        self.p=pal
        self.cache={}

    def hall(self,x,y,z,w,d,h,bays=5,style='hall',tile='tile',angle=0,quality=1):
        key=(w,d,h,bays,style,tile,quality)
        if key not in self.cache:
            b=Batch(self.p)
            base=min(.86,h*.13)
            b.box('plinth',0,0,base*.43,w+2.6,d+2.6,.86*base)
            b.box('stone',0,0,base-.06,w+2.86,d+2.86,.17)
            for i in range(round(base/.16)):
                H=base-.16*i
                b.box('stone',0,-d/2-1.58-i*.35,H*.48-.10,w*.4,.38,H*.96+.20)
            if quality:
                # Dressed stone courses, ledges and offset joints at the plinth.
                for side in [-1,1]:
                    for level,band,thick in [('plinth',base*.14,.11),('stone',base*.69,.054),('stone',base*.795,.071)]:
                        b.box(level,0,side*(d/2+1.31),band,w+2.74,.13,thick)
                        b.box(level,side*(w/2+1.31),0,band,.13,d+2.62,thick)
                    r=round((w+2.6)/1.9)
                    for k1 in range(r):
                        span=(w+2.6)/r
                        xx=-w/2-1.3+span*(k1+.5)
                        b.box('stone' if k1%4 else 'plinth',xx,side*(d/2+1.308),base*.425,span-.017,.029,.42*base)
            e=min(2.44,h*.342)
            pavilion=style=='pavilion'
            two=style in ('pavilion','tower')
            bare=style in ('pavilion','gallery','kiosk')
            self.frame(b,w,d,base,h,bays,bare,quality)
            self.roof(b,w,d,h,e,tile,'skirt' if two else style,quality)
            if two:
                W,D=w*.766,d*.766
                if pavilion:
                    lower=h+.62*e
                    self.frame(b,W,D,lower,h*1.52,bays,True,quality)
                    self.roof(b,W,D,h*1.52,e*1.09,tile,'kiosk',quality)
                else:
                    top=h+1.04*e
                    b.box('red',0,0,top-.18,W+3.06,D+3.06,.38)
                    b.box('wood',0,0,top,W+3.28,D+3.28,.13)
                    self.frame(b,W,D,top,top+h*.88,max(3,bays-2),False,quality)
                    self.roof(b,W,D,top+h*.88,e*.92,tile,'hall',quality)
                    for s in [-1,1]:
                        fence(b,(-W/2-1.4,s*(D/2+1.4)),(W/2+1.4,s*(D/2+1.4)),top,True)
                        fence(b,(s*(W/2+1.4),-D/2-1.4),(s*(W/2+1.4),D/2+1.4),top,True)
            self.cache[key]=b.data(style)
        ob=link_obj(self.cache[key],style,(x,y,z));ob.rotation_euler.z=angle
        halls.append((ob,*key))
        return ob

    def frame(self,b,w,d,z,t,bays,bare,q):
        H=t-z;R=min(.27,H*.045)
        b.box('wood',0,0,t+.17,w+.55,d+.55,.35)
        for flip in (0,1):
            W,D,n=(d,w,max(1,round(d/(w/bays)))) if flip else (w,d,bays)
            for sign in (-1,1):
                def pt(x,p,h):return (sign*(D/2+p),x,h) if flip else (x,sign*(D/2+p),h)
                openhall=False
                def beam(m,x,p,h,L,S,B):
                    if openhall and p<-.46 and abs(x)<W/(2*n):
                        if L<W/n:return
                        a=(L-W/n)/2
                        for f in [-1,1]:b.box(m,*pt(f*(L-a)/2,p,h),a,S,B)
                        return
                    b.box(m,*pt(x,p,h),S if flip else L,L if flip else S,B)
                beam('beam',0,0,t-H*.076,W+2*R,2*R,.151*H)
                if q:
                    for a,m in ((.018,'jade'),(.037,'gold'),(.13,'gold'),(.147,'jade')):
                        beam(m,0,0,t-a*H,W+2.14*R,2.36*R,.022 if m=='gold' else .082)
                for i in range(n+1):
                    x=-W/2+i*W/n
                    if not (flip and i in (0,n)) and not (q and not flip and sign<0):
                        b.rod('red',pt(x,0,z),pt(x,0,t),R,24 if q else 8,R*.91)
                        if q:
                            b.rod('stone',pt(x,0,z),pt(x,0,z+.18),R*1.51,12)
                            b.rod('plinth',pt(x,0,z+.18),pt(x,0,z+.32),R*1.5,12,R*1.13)
                            for dz,rr,hh,m in [(.018,1.64,.054,'stone'),(.132,1.57,.041,'stone'),(.192,1.49,.028,'stone'),(.261,1.36,.045,'stone'),(.324,1.17,.046,'wood'),(.37,1.05,.019,'gilt')]:
                                b.rod(m,pt(x,0,z+dz),pt(x,0,z+dz+hh),R*rr,18,R*rr*.94)
                            for k in (.15,.18):b.rod('gold',pt(x,0,t-k*H),pt(x,0,t-k*H+.04),R*1.025,12)
                    if i==n:continue
                    mid=x+.5*W/n;span=W/n
                    if q:
                        # Stacked bracket arms, tie beams and painted diamond cartouches.
                        for k in range(max(2,round(span/1.23))):
                            u=x+k*span/max(2,round(span/1.23))
                            for l in range(3):
                                if not flip and sign<0 and q==2:break
                                beam(('jade','blue','beam')[l],u,.22+l*.17,t-.08+l*.154,.38+l*.26,.38+l*.19,.157)
                                beam('red',u,.34+l*.2,t-.057+l*.154,.17,.53,.177)
                                for s in (-1,1):beam('gold',u+s*(.14+l*.12),.443+l*.099,t-.032+l*.154,.041,.045,.071)
                        beam('jade',mid,R+.008,t-.084*H,.67*span,.04,.063*H)
                        if sign<0 or q==2:
                            scrollwork(b,pt,mid,R+.053,t-H*.082,span,.108*H,q==2)
                            for a in [-1,1]:
                                beam('gilt',mid,R+.073,t-H*(.082+a*.055),span*.91,.021,.012)
                                for k1 in range(3):
                                    u=mid+a*span*(.384+.026*k1)
                                    beam('pale' if k1==1 else 'gilt',u,R+.057,t-.082*H,.017,.041,H*.089)
                            if not bare:
                                for a,m in [(0,'azurite'),(.071,'gilt'),(.083,'wood')]:
                                    beam(m,mid,-.36,t-H*.149-a,span,.19,.113 if not a else .024)
                    if bare:
                        if q and (sign>0 or flip):
                            for h in (.25,.87):beam('red',mid,0,z+h,span,.105,.103)
                            for j in range(1,10):beam('red',x+j*span/10,0,z+.55,.046,.06,.58)
                        continue
                if not bare:
                    if q and not flip and sign<0:continue  # Individual fitted doors in facade.py
                    inset=min(1.06,.14*D)
                    size=W-2*inset
                    beam('shadow',0,-inset-.11,z+H*.46,size+.12,.18,H*.92)
                    beam('wine',0,-inset,z+H*.17,size,.12,H*.34)
                    if q:
                        rows=max(2,round(size/.89));dx=size/rows
                        beam('paper',0,-inset,z+H*.592,size,.08,H*.502)
                        for k in range(rows):
                            cx=(k+.5)*dx-size/2
                            if openhall and abs(cx)<W/(2*n):continue
                            beam('red',cx-dx*.5,-inset+.085,z+H*.433,.095,.13,H*.867)
                            beam('red',cx,-inset+.059,z+H*.189,dx*.76,.048,H*.198)
                            for s in [-1,1]:
                                beam('gold',cx+dx*.38*s,-inset+.09,z+H*.189,.018,.021,H*.198)
                                for a in [-1,1]:
                                    b.rod('gold',pt(cx,-inset+.103,z+H*(.192+.077*a)),pt(cx+.29*s*dx,-inset+.103,z+.192*H),.013,4)
                            if not flip and sign<0:
                                panel(b,pt,cx,-inset+.116,z+H*.189,dx,.20*H)
                                if k%2==0:
                                    b.rod('gilt',pt(cx+.34*dx,-inset+.128,z+H*.415),pt(cx+.34*dx,-inset+.19,z+H*.415),.041,10)
                                if q==2:
                                    for u in (.395,.701,.788):
                                        for a1 in [-1,1]:
                                            for a2 in [-1,1]:
                                                b.rod('vermilion',pt(cx+dx*.335*a1,-inset+.119,z+H*u),pt(cx,-inset+.119,z+H*(u+.044*a2)),.015,4)
                            if not flip and sign<0 and q==2:
                                for a in range(1,6):beam('wood',cx+dx*(a/6-.5),-inset+.069,z+H*.586,.023,.057,H*.48)
                            else:
                                for a in [-1,0,1]:beam('wood',cx+dx*a/4,-inset+.069,z+H*.586,.031,.05,H*.48)
                        for j in range(1,15 if q==2 else 10):
                            beam('wood',0,-inset+.071,z+H*(.341+.49*j/(15 if q==2 else 10)),size,.05,.029)
                        if openhall:
                            for s0 in [-1,1]:
                                x0=s0*W/(2*n)
                                beam('red',x0,-inset,z+H*.432,.163,.39,H*.881)
                                beam('gilt',x0+s0*.105,-inset+.117,z+H*.432,.025,.11,H*.867)
                                for j0 in range(2):
                                    u=x0+s0*(.174+.15*j0)
                                    beam('wine',u,-inset-.28,z+H*.43,.123,.69,H*.841)
                                    beam('gilt',u,-inset+.076,z+H*.43,.015,.028,H*.763)
                            beam('red',0,-.38,z+H*.838,W/n+.23,.41,.21)
                        for a in (.064,.31,.35,.81,.856):beam('red',0,-inset+.108,z+H*a,size,.14,.113)
                    else:
                        for k in range(n):beam('wine',size*(k/n-.5),-inset+.11,z+H*.46,.13,.16,H*.92)

    def roof(self,b,w,d,z,e,tile,kind,q):
        A,B=w/2+e,d/2+e
        peak=kind=='kiosk';skirt=kind=='skirt';scroll=kind=='scroll'
        P=0 if peak else w*.398 if skirt else w*.5-d*.095
        Q=d*.398 if skirt else 0
        k=1 if peak or skirt else .525
        gain=(e*.94 if skirt else B*(.77 if peak else .61))
        def height(t,u):
            x=t-3.1*max(t-.84,0)**2 if scroll else t
            return z+.44+gain*x*(.46+.54*x)+e*(.52 if peak else .29)*abs(u)**8*max(0,1-t/k)**2
        def ax(t):return A-(A-P)*min(1,t/k)
        def ay(t):return B-(B-Q)*t
        def p(side,s,t,u,up=0):
            return ((s*ax(t),u*ay(t),height(t,u)+up) if side else (u*ax(t),s*ay(t),height(t,u)+up))
        for s in [-1,1]:
            for side in [0,1]:
                limit=k if side else 1
                segments=18 if q==2 else 12 if q else 6
                ts=[k*i/segments for i in range(segments+1)]
                if limit>k:ts+=[k+(1-k)*i/segments for i in range(1,segments+1)]
                M=52 if q==2 else 28 if q else 12
                for i in range(M):
                    u=i*2/M-1;v=u+2/M
                    for a,c in zip(ts,ts[1:]):
                        b.quad(tile,p(side,s,a,u),p(side,s,a,v),p(side,s,c,v),p(side,s,c,u))
                    b.quad(tile,p(side,s,0,u),p(side,s,0,v),p(side,s,0,v,-.125),p(side,s,0,u,-.125))
                    b.quad('wine',p(side,s,0,u,-.125),p(side,s,0,v,-.125),p(side,s,0,v,-.25),p(side,s,0,u,-.25))
                    b.quad('wood',p(side,s,0,u,-.25),p(side,s,0,v,-.25),p(side,s,.42,v,-.285),p(side,s,.42,u,-.285))
                if q:
                    steps=10 if q==2 and not side and s<0 else 4
                    angles=[pi*j/steps for j in range(steps+1)]
                    radius=B if side else A
                    count=round(radius*2/.226)
                    for i in range(count):
                        x=(i+.5)*2*radius/count-radius
                        stop=min(limit,(B-abs(x))/max(B-Q,.001) if side else (k*(A-abs(x))/(A-P) if abs(x)>P else 1))
                        if stop<=.001:continue
                        def at(t):
                            v=x/max(.0001,ay(t) if side else ax(t))
                            return V(p(side,s,t,v,.023))
                        n=max(2,round((ay(0) if not side else A-P)*stop/(.354 if q==2 else .538)));prev=None
                        # Real semicircular cover tiles. Each continuous course bends with the eave.
                        for j in range(n+1):
                            t=j*stop/n
                            r=at(t)
                            edge=[r+V((0,.075*cos(a),.071*sin(a))) if side else r+V((.075*cos(a),0,.071*sin(a))) for a in angles]
                            if prev:
                                # The lip of each overlapping cover tile throws a narrow shadow.
                                if q==2 or (not side and s<0):
                                    start=[v+V((0,0,.016)) for v in prev]
                                    for l in range(steps):b.quad(tile,prev[l],prev[l+1],start[l+1],start[l])
                                else:start=prev
                                for l in range(steps):b.quad(tile,start[l],start[l+1],edge[l+1],edge[l])
                            prev=edge
                        e0=at(0);v=V((s,0,0) if side else (0,s,0))
                        b.rod(tile,e0+v*.039,e0-v*.056,.082,24 if q==2 else 10)
                        if not side and s<0:
                            if q==2:
                                b.rod(tile,e0+v*.058,e0+v*.077,.069,24,.061)
                                b.rod('green' if tile=='green' else tile,e0+v*.077,e0+v*.089,.033,20)
                            if i%2==0:pendant(b,e0,side,s)
                            b.rod('jade',e0-v*.065-V((0,0,.259)),at(min(.29,stop))-V((0,0,.31)),.081,7)
                        if q==2:
                            b.rod(tile,e0+v*.049,e0+v*.064,.049,8)
                            b.rod('jade',e0-v*.13-V((0,0,.29)),at(min(.21,stop))-V((0,0,.3)),.053,6)
            if not (skirt or peak):
                for i in range(10):
                    t=k+(1-k)*i/10;u=k+(1-k)*(i+1)/10
                    b.quad('wine',p(1,s,t,-1),p(1,s,t,1),p(1,s,u,1),p(1,s,u,-1))
            for j in (-1,1):
                for i in range(12):
                    r=.147 if q else .12
                    b.rod(tile,p(0,s,i/12,j,.091),p(0,s,(i+1)/12,j,.091),r,7)
                if q:
                    for i in range(5):
                        base=V(p(0,s,k*(.066+i*.082),j,.237))
                        b.rod(tile,base,base+V((0,0,.155)),.081,6,.104)
                        b.rod(tile,base+V((0,0,.155)),base+V((.09*j,.09*s,.28)),.089,7,.022)
        top=height(1,0)
        if peak:
            for i,(r,r2,h) in enumerate([(.43,.25,.26),(.25,.36,.31),(.36,.11,.35),(.13,.011,.41)]):
                b.rod(tile if i==0 else 'gold',(0,0,top),(0,0,top+h),r,14,r2);top+=h
        elif not (skirt or scroll):
            b.box(tile,0,0,top+.13,2*P+.18,.4,.34)
            if q:
                for j in range(round(2*P/.39)):
                    u=-P+.16+.39*j
                    b.box(tile,u,-.201,top+.14,.368,.029,.202)
                    b.rod(tile,(u,-.204,top+.14),(u,-.236,top+.14),.084,10,.067)
                b.box(tile,0,0,top+.308,2*P,.48,.056)
            b.rod(tile,(-P,0,top+.39),(P,0,top+.39),.11,10)
            for s in [-1,1]:
                a=V((P*s,0,top+.12))
                for X,Z,r,r2 in [(.18,.56,.28,.23),(.16,.96,.23,.156),(-.18,1.21,.16,.069),(-.46,1.2,.073,.012)]:
                    d=V((s*(P+X),0,top+Z));b.rod(tile,a,d,r,9,r2);a=d

def fence(b,A,B,z,wood=False,joined=False):
    a,d=V((*A,z)),V((*B,z))-V((*A,z));L=d.length;ang=atan2(d.y,d.x)
    n=max(2,round(L/1.86));m='red' if wood else 'white'
    for i in range(n+1):
        p=a+d*(i/n)
        if i or not joined:
            b.box(m,p.x,p.y,p.z+.53,.16,.16,1.06,ang)
            b.box(m,p.x,p.y,p.z+1.06,.223,.223,.096,ang)
            b.rod(m,p+V((0,0,1.08)),p+V((0,0,1.25)),.123,8,.061)
        if i<n:
            for j in range(1,5):
                q=p+d*(j/(5*n));b.box(m,q.x,q.y,q.z+.53,.063,.09,.62,ang)
    p=a+d*.5
    for h,s in ((.21,.158),(.84,.128)):b.box(m,p.x,p.y,p.z+h,L,s,s,ang)
