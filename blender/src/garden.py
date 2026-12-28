# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
from studio import *
from mathutils import noise as field
from architecture import fence

class Garden:
    def __init__(self,pal):
        self.p=pal;self.cache={}
        self.rng=random.Random(229496)
        self.r=self.rng.uniform
        self.flora=random.Random(431097)
        self.terrain=Batch(pal)
        self.blades=Batch(pal)
        self.leaf=mat('叶色','ffffff',.74,0,0,vertex=True,foliage=True)

    def tree_mesh(self,kind,fine,variant):
        key=kind,fine,variant
        if key in self.cache:return self.cache[key]
        rng=random.Random(50+variant+sum(map(ord,kind)))
        r=rng.uniform;p=kind=='pine';willow=kind=='willow'
        colors={'pine':['1f3822','293b21','37472a','263e24','41552b'],
                'maple':['8f2610','cc4217','a8240d','d95c12','b9390f'],
                'amber':['b68720','ab5810','d7991b','df6612'],
                'willow':['61812e','879539','547026','657628'],
                'oak':['365123','405d23','425321','52632a','394e19'],
                'shrub':['50622a','435b19','657832','425625']}
        cc=[rgb(v) for v in colors[kind]]
        wood=Batch(self.p);lv=[];lf=[];lc=[]
        # Spread leaflets over terminal twigs, keeping a darker core and sunlit tips.
        def tuft(at,R,factor):
            col=rng.choice(cc);n=(107 if fine else 44)
            for j in range(n):
                a=r(0,tau);b=r(-1,1);q=r(.24,.99)**.58
                t=R*q*sqrt(1-b*b)
                o=at+V((t*cos(a),t*sin(a),R*b*q*(.38 if p else .81)))
                la=r(0,tau);sl=r(-.86,.86)
                size=r(.050,.126)*(1 if fine else 1.54)
                side=V((-sin(la),cos(la),r(-.62,.62)))*size*(.18 if p else .46)
                along=V((cos(la),sin(la),sl))*size
                i=len(lv)
                f=factor*r(.72,1.67)*(1+b*.34)
                tint=(col[0]*f,col[1]*f,col[2]*f,1.)
                if fine:
                    fold=V((0,0,.13*size))
                    lv.extend((o-along,o+side*.72-along*.44,o+side*.88+along*.21,o+along-fold,o-side*.88+along*.21,o-side*.72-along*.44))
                    lf.extend(((i,i+1,i+2,i+3),(i,i+3,i+4,i+5)))
                    lc.extend([tint]*6)
                else:
                    lv.extend((o-along,o+side,o+along,o-side))
                    lf.append((i,i+1,i+2,i+3))
                    lc.extend([tint]*4)
            if willow and fine:
                for j in range(1):
                    a=r(0,tau);w=V((.033*cos(a),.033*sin(a),.019));u=at+9*w
                    for k in range(rng.randint(9,18)):
                        v=u+V((.035*sin(k*.43+a),.021*cos(k*.31+a),-.23))
                        i=len(lv);lv.extend((u-w*.32,u+w*.34,v+w*.41,v-w*.38));lf.append((i,i+1,i+2,i+3));lc.extend([col]*4)
                        for sign in [-1,1]:
                            i=len(lv);v2=v+sign*w*.87;lv.extend((u,v2,v2-V((0,0,.101)),v));lf.append((i,i+1,i+2,i+3));lc.extend([col]*4)
                        u=v
        N=16 if fine else 10
        prev=V((0,0,-.6));theta=r(0,tau)
        for j in range(N):
            f=(j+.7)/N;rad=.326*(1-f)**.8+.035
            t=V((.54*sin(3.7*f+theta)-.54*sin(theta),.5*sin(f*4.2),8.72*f))
            wood.rod('bark',prev,t,rad*(1.65 if j==0 else 1),8,rad*.92);prev=t
            if j<N*(.33 if p else .22):continue
            for h in range(2 if fine else 1):
                a=j*2.398+theta+pi*h+r(-.32,.32)
                L=(1-f)**.56*r(2.75,4.95)*(1 if p else 1.19)
                u=t
                for k in range(3):
                    d=a+r(-.32,.32)
                    v=u+V((cos(d),sin(d),r(-.42,.35) if p else r(.19,.87)))*L/3
                    rr=min(.14,rad*.55)*(1-.24*k)
                    wood.rod('bark',u,v,rr,5,rr*.62);u=v
                    if k<1:continue
                    for s in (-1,1):
                        delta=a+s*r(.44,1.48)
                        end=v+V((cos(delta),sin(delta),r(.05,.42) if p else r(.3,1.41)))*r(.58,1.45)
                        wood.rod('bark',v,end,.043,5,.012)
                        for l in range(5 if fine else 3):
                            q1=delta+r(-1.77,1.77)
                            tip=end+V((cos(q1),sin(q1),r(-.16,.41) if p else r(-.38,.89)))*r(.21,.96)
                            if fine:wood.rod('bark',end,tip,.014,4,.005)
                            tuft(tip,r(.35,.76) if fine else r(.64,1.04),.67+.55*f)
        result=[wood.data(kind+' | 枝'),mesh(kind+' | 叶',lv,lf,[self.leaf],colors=lc)]
        self.cache[key]=result;return result

    def tree(self,x,y,z=0,h=10,kind='oak',near=False):
        shape=self.tree_mesh(kind,near,self.rng.randint(0,1))
        a=self.r(0,tau);scale=h/10
        width=scale*self.r(.82,1.21)*(1.65 if kind=='shrub' else 1)
        for data in shape:
            ob=link_obj(data,kind,(x,y,z));ob.rotation_euler.z=a;ob.scale=(width,width,scale)
    def grove(self,x,y,z,rx,ry,n,H=9,autumn=False,near=False):
        for i in range(n):
            a=self.r(0,tau);r=self.r(0,1)**.5
            self.tree(x+rx*r*cos(a),y+ry*r*sin(a),z,H*self.r(.52,1.51),self.rng.choice(('oak','maple','amber','maple','pine') if autumn else ('pine','oak','oak')),near)

    def rock(self,x,y,z,size):
        key='rock'+str(self.rng.randint(0,6))
        if key not in self.cache:
            v=[];f=[];idx=[];N=12
            for j in range(9):
                b=pi*(.04+.92*j/8)
                for i in range(N):
                    a=tau*i/N;u=V((cos(a)*sin(b),sin(a)*sin(b),-cos(b)))
                    t=u*self.r(.83,1.16)
                    v.append((t.x+.11*t.z,t.y,t.z*.87+.082*sin(a*2.)))
                    if j:
                        k=(j-1)*N+i;l=(j-1)*N+(i+1)%N
                        f.append((k,l,l+N,k+N));idx.append(2 if j<3 else 1 if j>5 and self.r(0,1)<.48 else 0)
            f.extend([tuple(reversed(range(N))),tuple(range(8*N,9*N))]);idx.extend([2,1])
            self.cache[key]=mesh(key,v,f,[self.p[m] for m in ['rock','moss','wet']],idx,smooth=True)
        ob=link_obj(self.cache[key],key,(x,y,z));ob.scale=(size*self.r(.66,1.48),size*self.r(.51,1.2),size*self.r(.49,1.52))
        ob.rotation_euler=(self.r(-.3,.3),self.r(-.27,.32),self.r(0,tau))

    def reeds(self,x,y,z,H=1,count=65):
        for i in range(count):
            a=self.r(0,tau);h=H*self.r(.32,1.27);w=V((-.021*sin(a),.021*cos(a),0))*H
            p=V((x+self.r(-.56,.56)*H,y+self.r(-.57,.57)*H,z))
            q=p+V((.11*cos(a),.11*sin(a),.58))*h;s=p+V((.38*cos(a),.38*sin(a),1))*h
            m=self.rng.choice(('grass','moss','grass','bank'))
            self.blades.quad(m,p-w,p+w,q+w*.73,q-w*.73)
            self.blades.quad(m,q-w*.73,q+w*.73,s+w*.06,s-w*.06)

    def island(self,x,y,rx,ry,h=1.4,seed=0,trees=False):
        N=164
        def edge(a,k):
            r=1+.054*sin(a*5+seed)+.036*cos(11*a)+.019*sin(18*a-seed)+.012*sin(29*a)
            return (x+k*rx*r*cos(a),y+k*ry*r*sin(a))
        level=[(0, h),(.83,h),(.93,h*.92),(.99,.4*h),(1.02,.05),(1.05,-.8)]
        for i in range(N):
            a=tau*i/N;b=tau*(i+1)/N
            for j in range(1,len(level)):
                u,k=level[j-1];v,l=level[j]
                self.terrain.quad('grass' if j<=2 else 'bank',(*edge(a,u),k),(*edge(a,v),l),(*edge(b,v),l),(*edge(b,u),k))
            if i%2==0:
                for j in range(3):
                    ratio=self.flora.uniform(.91,.986)
                    xx,yy=edge(a+self.flora.uniform(-.035,.035),ratio)
                    z=h*(.92-max(0,ratio-.93)*8.65)-.045
                    for k in range(17):
                        angle=self.flora.random()*tau
                        length=self.flora.uniform(.12,.51)
                        base=V((xx+.26*cos(angle),yy+.26*sin(angle),z-.076))
                        side=V((-sin(angle),cos(angle),0))*self.flora.uniform(.007,.018)
                        tip=base+V((.62*cos(angle),.62*sin(angle),1))*length
                        mid=base+V((.17*cos(angle),.17*sin(angle),.66))*length
                        m=self.flora.choice(('grass','moss','grass'))
                        self.blades.push(m,[base-side,base+side,mid+side*.65,mid-side*.65,tip],[(0,1,2,3),(3,2,4)])
                x1,y1=edge(a,.994)
                self.rock(x1,y1,.28,self.r(.48,1.49))
                if self.rng.random()<.42:self.reeds(x1,y1,.28,self.r(.44,1.51))
                if trees and i%4==0:self.tree(*edge(a,.83),h,self.r(4,10))
    def horizon(self,radius,autumn=False,far=False):
        N=276;phase=self.r(0,tau)
        for band in range(4):
            def point(a,i):
                l=radius*(1+.18*i)+band*195
                x=l*sin(a);y=l*cos(a)
                z=-4 if i==0 else (2+min(1,i*.25)*8 if band==0 else 9+band*9+i*9)
                if i and band:z+=max(0,field.fractal(V((x*.005,y*.005,i*.18)),1.0,2.,5)*26)+sin(a*9)*7
                return (x,y,z)
            for i in range(N):
                a=i*tau/N;b=(i+1)*tau/N
                for j in range(4):self.terrain.quad('hill',point(a,j),point(b,j),point(b,j+1),point(a,j+1))
                if band==0 and not far and cos(a)>-.67:
                    for j in range(2):
                        k=radius*(1.07+self.r(.0,.22));theta=a+self.r(-.017,.017)
                        self.tree(k*sin(theta),k*cos(theta),self.r(.3,4.7),self.r(7,19),self.rng.choice(['pine','oak','maple' if autumn else 'oak']))
    def finish(self):
        if self.terrain.v:self.terrain.finish('山形 · 驳岸')
        if self.blades.v:self.blades.finish('芦草')
