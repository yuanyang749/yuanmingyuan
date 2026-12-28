# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Models for the lotus beds, peonies and rice. All sizes are in metres."""
from studio import Batch, V, link_obj, mat, mesh, rgb, sin, cos, pi, tau, sqrt
import random

class Plants:
    def __init__(self, garden, materials, shot):
        self.garden = garden
        self.p = materials
        self.rng = random.Random(3023 + shot)
        self.library = {}
        self.thin = mat('透光花瓣','ffffff',.48,0,0,vertex=True,foliage=True)
        self.green = mat('叶脉','ffffff',.50,14,.002,vertex=True,foliage=True)
        self.used = {}

    def plant(self, key, build, at, scale, tilt, layer):
        if key not in self.library:
            self.library[key] = build()
        ob = link_obj(self.library[key],key,at)
        ob.rotation_euler = tilt
        ob.scale = (scale,)*3
        ob.pass_index = layer

    def pad(self, variant):
        # The petiole meets the middle of the blade. Pleats widen towards the rim.
        palette = ['47773a','538341','6d9646','56884e','336b3c','739f51','477e4b']
        base = rgb(palette[variant % len(palette)])
        verts, faces, colors = [], [], []
        n = 96
        for j in range(9):
            t = .004 + .996*j/8
            for k in range(n):
                a = tau*k/n
                radial = t*(1+.053*sin(3*a+variant)+.024*cos(8*a)+.012*sin(17*a))
                z = (.25+.07*cos(variant))*t**1.4 + t*t*(.12*sin(3*a-variant)+.061*sin(6*a+.3*variant)+.031*cos(16*a))-.048*(1-t)**7
                verts.append((radial*cos(a),.93*radial*sin(a),z))
                vein = (.28 if k%6==0 else -.04)*(.98-.34*t)
                gain = .89+.23*t+vein+.08*sin(16*a+.4)+.23*t**10
                colors.append(tuple(c*gain for c in base[:3])+(1.,))
                if j:
                    l = j*n+k
                    m = j*n+(k+1)%n
                    faces.append((l-n,l,m,m-n))
        faces.append(tuple(range(n)))
        return mesh('荷叶',verts,faces,[self.green],colors=colors,smooth=True)

    def flower(self, tone, variant, lotus):
        # Separate curved, overlapping petals with darker tips and translucent edges.
        blush = rgb(tone)
        ivory = rgb('fff1d5')
        verts, faces, colors = [], [], []
        rng = random.Random(variant+871)
        count = 21 if lotus else 37
        for k in range(count):
            u = k/count
            a = k*2.39996 + rng.uniform(-.12,.12)
            length = (1-.49*u)*rng.uniform(.89,1.09)
            rise = (.25+.90*u+.09*variant if lotus else .28+.34*u)*rng.uniform(.82,1.14)
            curl = rng.uniform(-.09,.11)
            petal = rng.uniform(.79,1.19)
            for j in range(8):
                t = j/7
                for l in range(7):
                    v = l/3-1
                    width = (.37 if lotus else .42)*length
                    spread = v*width*(max(0.,sin(pi*t))**.61 if lotus else (.11+.86*sin(2.11*t)**.81))
                    radius = .045+length*(t**1.21)*(1.-.14*v*v)
                    z = rise*(1-(1-t)**1.7)+.14*v*v*sin(2.24*t)+curl*t*v
                    if not lotus: z+=t**4*(.076*sin(7*v+a)+.07*sin(15*v+3*a))-.24*t**3
                    verts.append((radius*cos(a)-spread*sin(a),radius*sin(a)+spread*cos(a),z))
                    factor = (.16+.81*t**2.18+.16*abs(v) if lotus else .97-.13*t+.072*sin(a))
                    factor = min(1,max(0,factor))
                    gain = (.56+.57*t+.06*cos(12*v))*petal
                    colors.append(tuple((ivory[c]*(1-factor)+blush[c]*factor)*gain for c in range(3))+(1.,))
                    if j and l:
                        m = len(verts)-1
                        faces.append((m-8,m-1,m,m-7))
        return mesh('花瓣',verts,faces,[self.thin],colors=colors,smooth=True)

    def bloom(self, stem, at, size, tone, lotus):
        r = self.rng.uniform
        k = self.rng.randrange(4)
        layer = 4 if lotus else 5
        self.plant('莲花' + tone+str(k) if lotus else '牡丹'+tone+str(k),
                   lambda:self.flower(tone,k,lotus),at,size,(r(-.26,.26),r(-.25,.25),r(0,tau)),layer)
        pos = V(at)
        stem.rod('grain',pos,pos+V((0,0,.68*size)),.091*size,9,.135*size)
        for j in range(14):
            a = j*2.4
            end = pos+V((.21*cos(a),.21*sin(a),r(.48,.79)))*size
            stem.rod('grain',pos,end,.013*size,3,.03*size)

    def lotus(self,x,y,w,d,n=245):
        r = self.rng.uniform
        stems = Batch(self.p)
        for j in range(n):
            a = r(0,tau)
            radial = sqrt(r(0,1))
            px = x+radial*w*cos(a)
            py = y+radial*d*sin(a)
            size = r(.142,.394)
            cell = (round(px*2.8),round(py*2.8))
            if cell in self.used:continue
            self.used[cell] = True
            z = r(.018,.046) if j%4==0 else r(.19,.64)
            tilt = min(.57,z/size*.51)
            stems.rod('leaf',(px+.054,py-.024,-.14),(px,py,z),.009,5)
            variant = self.rng.randrange(10)
            self.plant('莲叶'+str(variant),lambda:self.pad(variant),(px,py,z),size,
                       (r(-tilt,tilt),r(-tilt,tilt),r(0,tau)),4)
            if j%6:continue
            height = r(.56,1.07)
            top = (px+r(-.23,.23),py+r(-.19,.19),height)
            stems.rod('leaf',(px+.082,py,.0),top,.01,5)
            self.bloom(stems,top,r(.105,.188),self.rng.choice(['ec5578','e74676','ff9dba','f0a0ac']),True)
        if stems.v:stems.finish('荷梗').pass_index = 4

    def bed(self,x,y,rx,ry,h=.84,cols=('rose','cream','peony')):
        r = self.rng.uniform
        colors = {'rose':'fa7f9a','cream':'fff2dd','peony':'c61950'}
        stems = Batch(self.p)
        for j in range(int(rx*ry*4.4)+1):
            xx,yy = x+r(-rx,rx),y+r(-ry,ry)
            top = 1.55+h*r(.57,1.09)
            self.garden.tree(xx,yy,1.55,(top-1.55)*.89,'shrub')
            self.garden.reeds(xx,yy,1.49,r(.20,.46),46)
            tone = colors[self.rng.choice(cols)]
            for k in range(self.rng.randint(4,8)):
                a = k*2.4
                R = h*r(.08,.52)
                point = V((xx+R*cos(a),yy+R*sin(a),top+h*r(-.13,.22)))
                foot = V((xx,yy,1.54))
                stems.rod('leaf',foot,point,.009,5,.005)
                for l in range(7):
                    t = r(.21,.91)
                    dir = a+2.4*l
                    p = foot.lerp(point,t)
                    length = r(.09,.22)
                    tip = p+V((cos(dir),sin(dir),r(-.3,.46)))*length
                    mid = p.lerp(tip,.54)+V((0,0,.027))
                    side = V((-sin(dir),cos(dir),0))*.24*length
                    stems.push('leaf',[p,mid-side,tip,mid+side,mid],[(u,(u+1)%4,4) for u in range(4)])
                self.bloom(stems,point,r(.068,.135)*h,tone,False)
        stems.finish('牡丹枝').pass_index = 5


    def rice(self, gold):
        # Each instanced patch has staggered rows of bent blades and drooping panicles.
        r = self.rng.uniform
        verts, faces, colors = [], [], []
        def ribbon(x, y, z, a, length, lean, width, droop, tone):
            u, v = cos(a), sin(a)
            for j in range(5):
                t = j*.25
                d = lean*(.27*t + .73*t*t)
                h = z + length*t - droop*t**3
                w = width*(1-.98*t**2)
                for sign in (-1,1):
                    verts.append((x+d*u-sign*w*v, y+d*v+sign*w*u, h+sign*w*.28))
                    colors.append(tuple(c*(.47+.69*t+sign*.085) for c in tone[:3])+(1.,))
                if j:
                    n = len(verts)
                    faces.append((n-4,n-3,n-1,n-2))
        blades = [rgb(x) for x in (['949033','aba643','a68b32','b9a146'] if gold else ['608629','799e32','6e9126','496926'])]
        grain = [rgb(x) for x in ('dba449','ebbc59','c2872c')]
        for i in range(8):
            for j in range(7):
                x,y = (i+r(.25,.75))/8-.5, (j+r(.3,.7))/7-.5
                h = r(.59,.81)
                for k in range(8):
                    ribbon(x,y,0,k*2.4+r(-.4,.4),h*r(.75,1.15),r(.05,.18),.009,r(.06,.28),self.rng.choice(blades))
                if gold:
                    a = r(-1.3,1.3)
                    ribbon(x,y,0,a,h,.044,.006,0,blades[2])
                    for shift in (-.47,.0,.47):
                        ribbon(x+.044*cos(a),y+.044*sin(a),h,a+shift,.135,r(.075,.14),.009,r(.167,.26),self.rng.choice(grain))
        return mesh('稻穗',verts,faces,[self.green],colors=colors,smooth=True)

    def field(self, b, x, y, w, d, gold):
        b.box('bank',x,y,.42,w,d,2)
        width = w/6-.39
        nx, ny = max(1,round(width/1.55)),max(1,round((d-.25)/1.55))
        for m in range(6):
            xx = x+w*(m/6-.5)+w/12
            b.box('grain' if gold else 'reeds',xx,y,1.41,width,d-.25,.11)
            for row in range(ny):
                for col in range(nx):
                    key = ('秋稻' if gold else '青稻')+str(self.rng.randrange(4))
                    if key not in self.library:
                        self.library[key] = self.rice(gold)
                    at = xx+width*((col+.5)/nx-.5),y+(d-.25)*((row+.5)/ny-.5),1.445
                    ob = link_obj(self.library[key],key,at)
                    ob.scale = width/nx,(d-.25)/ny,self.rng.uniform(.93,1.07)
                    ob.pass_index = 6
