# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fine timber, column and fitting profiles. Local in metres, front towards negative Y."""
import bpy,numpy as np
from math import cos,sin,sqrt,pi,tau
from mathutils import Vector
from materials import surface
D=bpy.data


def create_finish(key,tones,scale,rough,metal=0,coat=0,bump=.00035):
    m=D.materials.new(key);m.use_nodes=True
    surface(m.name,tones,scale,rough,metal,coat,bump)
    return m.node_tree

def materials():
    create_finish('檀红 · 直纹',('421410','6c2116','87311d'),(84,38,6),(.30,.47),coat=.19)
    create_finish('檀红 · 横纹',('431713','702318','8f3020'),(5,41,90),(.33,.49),coat=.16)
    create_finish('红棂',('49140e','722115','943421'),(25,32,24),(.34,.51),coat=.14)
    create_finish('棂边',('611b12','8b301f','a03c26'),(51,30,51),(.29,.44),coat=.18)
    create_finish('描金',('926023','c49145','e5b867'),(61,25,51),(.30,.5),.81,.05)
    create_finish('鎏金铜',('71421f','b77c38','e6b86b'),(19,21,14),(.25,.42),.91,.05,.00051)
    create_finish('古铜',('362011','71411d','b57b3b'),(35,24,22),(.31,.51),.78,.03)
    create_finish('退晕青',('062a2c','114743','1f6355'),(13,38,80),(.44,.64),coat=.06)
    create_finish('深靛',('0a1e2a','0e313f','1f4861'),(18,40,65),(.43,.62),coat=.05)
    create_finish('暗缝',('130b08','24100a','32140d'),(21,64,45),(.58,.69))
    create_finish('楣红',('53130e','7d2117','982b1c'),(12,42,60),(.3,.49),coat=.21)
    # Fibres and a soft transmitted lobe allow side light through the paper.
    tree=create_finish('夹纱窗纸',('bfa97e','ddc9a1','eddcbb'),(59,6,146),(.72,.85),bump=.00039)
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
    bs.inputs['Sheen Weight'].default_value=.19
    tx=tree.nodes.new('ShaderNodeBsdfTranslucent');tx.location=(160,-355)
    mix=tree.nodes.new('ShaderNodeMixShader');mix.location=(445,210)
    mix.inputs[0].default_value=.38
    out.location=(764,210)
    tree.links.new(bs.inputs['Base Color'].links[0].from_socket,tx.inputs[0])
    tree.links.new(bs.inputs['Normal'].links[0].from_socket,tx.inputs['Normal'])
    tree.links.new(bs.outputs[0],mix.inputs[1]);tree.links.new(tx.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],out.inputs[0])
    # Add fine raised lacquer, faint brush lines and a rougher hand-rubbed coat.
    tree=create_finish('朱漆 · 大柱',('741807','942316','ad3522'),(61,66,4.9),(.30,.475),coat=.245,bump=.00042)
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    src=next(n for n in tree.nodes if n.type=='TEX_COORD')
    noise=next(n for n in tree.nodes if n.type=='TEX_NOISE' and n.inputs['Scale'].default_value==1)
    noise.inputs['Distortion'].default_value=1.42
    coat=tree.nodes.new('ShaderNodeMapRange');coat.location=(-212,-637)
    noise=tree.nodes.new('ShaderNodeTexNoise');noise.location=(-580,-635)
    noise.inputs['Scale'].default_value=6.6;noise.inputs['Detail'].default_value=4.8
    for j,a in enumerate((.3,.72,.222,.359),1):coat.inputs[j].default_value=a
    tree.links.new(src.outputs['Object'],noise.inputs['Vector'])
    tree.links.new(noise.outputs['Fac'],coat.inputs['Value'])
    tree.links.new(coat.outputs[0],bs.inputs['Coat Roughness'])

def node(data,name,loc=(0,0,0)):
    o=D.objects.new(name,data)
    bpy.context.scene.collection.objects.link(o);o.location=loc
    return o

class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.mats={};self.mi=[];self.sm=[]
    def add(self,m,vs,fs,smooth=False):
        n=len(self.v)
        self.v.extend(vs)
        self.f.extend(tuple(j+n for j in face) for face in fs)
        self.mi.extend([self.mats.setdefault(m,len(self.mats))]*len(fs))
        self.sm.extend([smooth]*len(fs))
    def box(self,m,x,y,z,w,d,h):
        vs=[(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.add(m,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def lathe(self,m,x,y,z,profile,n=48,front=False):
        vs=[]
        for h,r in profile:
            for j in range(n):
                u,v=r*cos(tau*j/n),r*sin(tau*j/n)
                vs.append((x+u,y-h,z+v) if front else (x+u,y+v,z+h))
        faces=[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for k in range(0,len(vs)-n,n) for i in range(n)]
        self.add(m,vs,faces,True)
    def disc(self,m,x,y,z,r,d,n=24):
        self.lathe(m,x,y,z,[(0,.89*r),(d*.32,r),(d*.76,.92*r),(d,.55*r),(d*1.09,0)],n,True)
    def cord(self,m,pts,r,steps=8):
        vs=[];fs=[];points=[Vector(p) for p in pts]
        for i,p in enumerate(points):
            tangent=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
            along=Vector((0,1,0)).cross(tangent).normalized()
            up=tangent.cross(along)
            rad=r[i] if isinstance(r,(list,tuple,np.ndarray)) else r
            for j in range(steps):vs.append(p+float(rad)*(along*cos(tau*j/steps)+up*sin(tau*j/steps)))
            if i:
                for j in range(steps):
                    a=i*steps+j;b=i*steps+(j+1)%steps
                    fs.append((a-steps,b-steps,b,a))
        self.add(m,vs,fs,True)
    def bar(self,m,a,b,y,w,d):
        # A gently rounded leading arris on each narrow lattice bar.
        dx=b[0]-a[0];dz=b[1]-a[1];length=np.hypot(dx,dz)
        sx=-.5*w*dz/length;sz=.5*w*dx/length
        profile=[(-1,d),(-1,.003),(-.79,.0007),(-.39,0),(.39,0),(.79,.0007),(1,.003),(1,d)]
        vs=[(x+u*sx,y+t,z+u*sz) for x,z in (a,b) for u,t in profile]
        self.add(m,vs,[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)])
    def finish(self,name,loc=(0,0,0),bevel=0):
        g=D.meshes.new(name);g.from_pydata(self.v,[],self.f)
        for m in self.mats:g.materials.append(D.materials[m])
        g.polygons.foreach_set('material_index',np.array(self.mi,np.int32))
        g.polygons.foreach_set('use_smooth',np.array(self.sm,bool))
        g.update();o=node(g,name,loc)
        if bevel:
            b=o.modifiers.new('磨圆棱边','BEVEL')
            b.width=bevel;b.segments=3;b.limit_method='ANGLE';b.harden_normals=True
        return o

def lattice(b,w,h):
    pitch=w/4;step=pitch*sqrt(3)/2
    nx=4;nz=round(h/step)
    step=h/nz
    front=-.101
    for row in range(nz+1):
        z=h*row/nz-h/2
        for i in range(-1,nx+1):
            x=(i+.5*(row%2))*pitch-w/2
            if x<-w/2-.001 or x>w/2+.001:continue
            if row and row<nz and x<w/2-.002:
                b.bar('红棂',(x,z),(min(x+pitch,w/2+.004),z),front,.024,.047)
            if row%2 and i==0:
                b.bar('红棂',(-w/2-.004,z),(x,z),front,.024,.047)
            if row<nz:
                for sign in (-1,1):
                    x1=x+pitch*.5*sign
                    if abs(x1)<w/2+.001:b.bar('红棂',(x,z),(x1,z+step),front+sign*.0004,.023,.046)
            if row in (0,nz) or abs(x)>w*.5-.001:continue
            b.disc('棂边',x,front+.003,z,.021,.009,12)
            b.disc('檀红 · 直纹',x,front-.004,z,.012,.006,12)
            for j in range(6):
                a=tau*j/6+pi/6
                pts=[]
                for u in (-1,-.65,-.32,0,.32,.65,1):
                    v=.0272*u
                    r=.044+.025*(1-u*u)**.75
                    pts.append((x+r*cos(a)-v*sin(a),front+.006,z+v*cos(a)+r*sin(a)))
                b.cord('红棂',pts,.0098,7)
                # A carved leaf tracks each spoke, keeping the centre open to light.
                t=a-pi/6
                b.cord('棂边',[(x+r*cos(t),front,z+r*sin(t)) for r in (.009,.028,.047,.070)],(.002,.006,.004,.0004),6)

def cubic(pts,n=14):
    a,b,c,d=np.asarray(pts)
    t=np.linspace(0,1,n)[:,None]
    return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3

def cheek():
    frame=Mesh();tracery=Mesh()
    # Profile measured away from the post and down from the load-bearing beam.
    rim=[(.154,.004),(.99,.004),(.99,.041),(.961,.067),(.861,.067)]
    for a,b,c in [((.823,.068),(.8,.105),(.76,.12)),
                  ((.731,.135),(.63,.096),(.59,.156)),
                  ((.578,.177),(.57,.214),(.516,.219)),
                  ((.47,.224),(.453,.201),(.432,.211)),
                  ((.395,.232),(.431,.27),(.373,.284)),
                  ((.337,.296),(.306,.284),(.292,.312)),
                  ((.264,.343),(.307,.368),(.251,.397))]:
        rim.extend(cubic([rim[-1],a,b,c],10)[1:])
    rim.extend([(.207,.404),(.158,.399)])
    def wood(m,coords,front,back):
        l=len(coords)
        v=[(a,y,-h) for y in (front,back) for a,h in coords]
        fs=[tuple(reversed(range(l))),tuple(range(l,2*l))]
        fs.extend((i,(i+1)%l,l+(i+1)%l,l+i) for i in range(l))
        frame.add(m,v,fs)
    wood('退晕青',rim,-.081,.086)
    def inset(k,dy):
        return [(.16+(a-.16)*k,dy+(h-.004)*k) for a,h in rim]
    wood('深靛',inset(.89,.012),-.089,-.076)
    wood('jade',inset(.785,.021),-.096,-.081)
    for pts,mat,r,depth in [(inset(.936,.009),'描金',.004,.086),(inset(.824,.017),'malachite',.005,.092)]:
        tracery.cord(mat,[(a,-depth,-b) for a,b in pts[2:-2]],r,7)
    # The rolling tip, two subsidiary lobes and fine outlines are continuous carved ridges.
    for n,(x,z,r) in enumerate([(.274,.112,.084),(.426,.083,.048),(.269,.239,.039),(.61,.071,.031)]):
        a=np.linspace(0,1,49)
        rad=r*(1.-.897*a)
        v=a*7.36+(.77 if n%2 else -.28)
        path=np.stack((x+rad*np.cos(v),z+rad*np.sin(v)),axis=1)
        thick=np.sin(a*pi)**.57
        tracery.cord('malachite' if n%2 else 'azurite',[(u,-.101,-w) for u,w in path],.007+.008*thick,8)
        tracery.cord('描金',[(u,-.111-.005*t,-w) for (u,w),t in zip(path,thick)],.002+.002*thick,8)
        tracery.disc('描金',path[-1][0],-.11,-path[-1][1],.009,.005,12)
    for curve in [[(.207,.31),(.423,.246),(.302,.111),(.548,.058)],[(.184,.161),(.28,.026),(.412,.046),(.592,.041)]]:
        pts=cubic(curve,39);w=np.sin(np.linspace(0,pi,39))**.72
        tracery.cord('malachite',[(x,-.106,-z) for x,z in pts],.001+w*.012,8)
        tracery.cord('描金',[(x,-.11-i*.009,-z) for (x,z),i in zip(pts,w)],.0005+.0028*w,8)
    frame.box('退晕青',.605,0,.012,.943,.192,.052)
    frame.box('深靛',.59,0,-.012,.90,.179,.019)
    frame.box('描金',.58,0,-.019,.874,.184,.005)
    templates=[frame.finish('雀替 · 托枋与如意曲边',bevel=.0027),tracery.finish('雀替 · 卷云与描金')]
    return templates

def leaf(width,rich):
    frame=Mesh();bars=Mesh();metal=Mesh()
    w=width-.134;h=1.935
    if rich:
        lattice(bars,w,h)
    else:
        for i in range(1,5):
            x=w*(i/5-.5)
            bars.bar('红棂',(x,-h/2),(x,h/2),-.102,.029,.051)
        for i in range(1,11):
            z=h*(i/11-.5)
            bars.bar('红棂',(-w/2,z),(w/2,z),-.101,.024,.048)
        for sign in (-1,1):
            for s in (-1,1):
                bars.bar('棂边',(sign*.5*w,s*.334*h),(sign*.18*w,s*.5*h),-.109,.029,.042)
    bars.box('夹纱窗纸',0,-.042,0,w+.054,.002,h+.045)
    frame.box('檀红 · 横纹',0,-.017,-1.378,width-.035,.104,.798)
    for a in (-1,1):
        frame.box('檀红 · 直纹',a*(width/2-.035),-.061,-.71,.065,.136,3.45)
        frame.box('棂边',a*(width/2-.055),-.13,-.668,.012,.013,3.367)
        frame.box('暗缝',a*(width/2-.009),-.128,-.666,.006,.01,3.36)
    for z,depth,th in [(1.00,.135,.082),(-1.001,.148,.077),(-1.223,.143,.065),(-2.33,.166,.087)]:
        frame.box('檀红 · 横纹',0,-.062,z,width-.125,depth,th)
    for a in (-1,1):
        frame.box('檀红 · 直纹',a*(w/2-.005),-.104,0,.021,.048,h+.003)
        frame.box('檀红 · 横纹',0,-.104,a*(h/2-.006),w,.048,.027)
        for u in (-1,1):
            metal.disc('古铜',a*(width/2-.035),-.13,u*.984,.012,.006,16)
        for z in (-1.045,-1.184,-1.264):
            frame.box('棂边',0,-.110,z,w,.036,.023)
            metal.box('描金',0,-.13,z,w,.004,.0035)
    frame.box('檀红 · 横纹',0,-.082,-1.114,w-.011,.037,.14)
    # Folded ribbons and incised lines on the recessed waist panel.
    for j in (-1,0,1):
        xx=j*w*.303
        for a in (-1,1):
            pts=[(xx+w*.144*t,-.105,-1.114+a*.046*(1-abs(t)**.7)) for t in np.linspace(-1,1,13)]
            metal.cord('棂边',pts,.008,7)
        metal.disc('古铜',xx,-.106,-1.114,.026,.009)
        metal.disc('描金',xx,-.115,-1.114,.012,.008)
    for a in (-1,1):
        frame.box('檀红 · 直纹',a*(w*.5-.017),-.101,-1.788,.035,.061,1.034)
        metal.box('描金',a*(w*.5-.031),-.132,-1.77,.004,.002,.984)
    frame.box('檀红 · 横纹',0,-.098,-1.78,w-.065,.041,.991)
    for u in (-1,1):
        # Key-fret corner inserts on the lower panels.
        pts=[(.09,.019),(.06,.019),(.06,.095),(.128,.095),(.128,.053),(.097,.053),(.097,.071)]
        q=[(u*(w*.5-i),-.123,-1.273-j) for i,j in pts]
        metal.cord('描金',q,.0048)
        metal.cord('棂边',[(u*(w*.5-i),-.121,-1.277-j) for i,j in [(.035,.151),(.18,.151),(.18,0)]],.008)
    # Quiet raised centre on the skirt panel and a recessed moulding.
    frame.box('楣红',0,-.122,-1.805,w-.163,.051,.787)
    for s1 in (-1,1):
        frame.box('棂边',s1*(w/2-.09),-.147,-1.805,.019,.017,.771)
        frame.box('棂边',0,-.147,-1.805+s1*.381,w-.16,.017,.022)
        if rich:
            for s2 in (-1,1):
                pts=[(s1*(w-.23)*.5*sin(a),-.151,-1.805+s2*.308*cos(a)) for a in np.linspace(0,pi/2,13)]
                metal.cord('檀红 · 横纹',pts,.014,7)
                metal.cord('描金',[(x,-.162,z) for x,y,z in pts],.0033,6)
    if rich:
        for k in range(8):
            a=tau*k/8
            metal.cord('棂边',[(r*cos(a),-.15,-1.805+r*sin(a)) for r in (.012,.045,.096,.169,.209)],(.008,.023,.032,.014,.002),8)
        metal.disc('古铜',0,-.157,-1.805,.045,.019)
    # Two leaves share the lock furniture at the joint.
    x=width*.5-.053;z=-.832
    metal.disc('古铜',x,-.130,z,.053,.008,24)
    metal.disc('鎏金铜',x,-.138,z,.045,.007,24)
    metal.disc('古铜',x,-.144,z,.035,.01,24)
    metal.disc('鎏金铜',x,-.149,z,.019,.024,24)
    metal.cord('鎏金铜',[(x+.036*cos(a),-.162+.005*sin(a),z-.042+.048*sin(a)) for a in np.linspace(0,tau,33)],.0058,9)
    prototype=[frame.finish('槅扇 · 边梃与绦环板',bevel=.0029),bars.finish('槅心 · 菱花与窗纸' if rich else '槅心 · 方棂与窗纸'),metal.finish('铜饰 · 铺首与垂环')]
    return prototype
