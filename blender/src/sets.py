from garden import *
from architecture import Carpenters
SHOTS=[
 dict(name='圆明三园',eye=(-185,-2080,1590),aim=(4,-101,0),lens=26.7,sun=(-1,.16,.41),exposure=-.34,water=0),
 dict(name='九洲清晏',eye=(-28,-79,13.4),aim=(-.72,-4,3.45),lens=39,sun=(-.88,-.54,.56),exposure=-.58,water=0),
 dict(name='正大光明',eye=(14,-36,3.15),aim=(0,-3,5.36),lens=32,sun=(-1,-.58,.43),exposure=-.47),
 dict(name='万方安和',eye=(21,-36,89),aim=(0,-2.1,1),lens=28,sun=(-.94,-.37,.7),exposure=-.7,water=0),
 dict(name='蓬岛瑶台',eye=(43,-127,53),aim=(6,-3,3.3),lens=38,sun=(-.81,-.5,.57),exposure=-.6,water=0),
 dict(name='方壶胜境',eye=(-33,-136,15.18),aim=(0,2,9.46),lens=43,sun=(-.83,-.52,.38),exposure=-.39,water=0),
 dict(name='海晏堂',eye=(-6.5,-40.5,4.56),aim=(-.27,-4,5.03),lens=32.5,sun=(.78,-.43,.67),exposure=-.68,water=.50),
 dict(name='涵秋馆',eye=(-22,-64,4.92),aim=(-5,-6,4.47),lens=35,sun=(1,-.48,.285),exposure=-.17,water=0),
]
def plaque(p,words,x,y,z):
    b=Batch(p)
    width=5 if len(words)==4 else 4.04
    b.box('gold',x,y,z,width,.21,1.42)
    b.box('beam',x,y-.105,z,width-.16,.05,1.28)
    b.finish('匾框')
    f=D.curves.new(words,'FONT');f.body=words[::-1]
    f.font=D.fonts.load(str(WORK/'tablet.ttf') if words=='圓明園' else '/System/Library/Fonts/Supplemental/Songti.ttc')
    f.align_x='CENTER';f.align_y='CENTER';f.size=1.09;f.space_character=1.04
    f.extrude=.011;f.bevel_depth=.003
    f.materials.append(p['gold']);ob=link_obj(f,words,(x,y-.148,z));ob.rotation_euler.x=pi/2
    C.view_layer.objects.active=ob;ob.select_set(True)
    bpy.ops.object.convert(target="MESH");ob.select_set(False)

def lake(z=0,pond=False):
    m=mat('湖面','1e453a',.053,0)
    nt=m.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['IOR'].default_value=1.333
    bs.inputs['Base Color'].default_value=(.013,.041,.036,1.)
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.78;n.inputs['Detail'].default_value=2
    nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],n.inputs[0])
    b=nt.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.029;b.inputs['Strength'].default_value=.31
    nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],bs.inputs['Normal'])
    if pond:v=[(9.43*cos(i*tau/120),-13+7.59*sin(i*tau/120),z) for i in range(120)]
    else:v=[(-1850,-1650,z),(1850,-1650,z),(1850,1650,z),(-1850,1650,z)]
    o=link_obj(mesh('Water',v,[tuple(range(len(v)))],[m]),'水光')
    o.pass_index=1

def terrace(b,x,y,z,w,d):
    b.box('plinth',x,y,(z-1)/2-.087,w,d,z+.84)
    b.box('stone',x,y,z-.16,w+.43,d+.43,.32)
    b.box('wet',x,y,.1,w+.12,d+.12,.47)

def bridge(b,a,c,H=.97,h=1.45,w=3.2,covered=False):
    dx,dy=c[0]-a[0],c[1]-a[1];l=sqrt(dx**2+dy**2);theta=atan2(dy,dx)
    def pt(t,s,u=0):return (a[0]+dx*t-dy/l*s,a[1]+dy*t+dx/l*s,H+4*t*(1-t)*h+u)
    N=round(l/.3)
    for i in range(N):
        t=(i+.5)/N
        b.box('wood',*pt(t,0,-.13),l/N-.01,w,.26,theta)
        for s in (-w*.47,w*.47):
            if i%5==0:
                x,y,z=pt(i/N,s)
                b.rod('wood',(x,y,-.5),(x,y,z),.16,8)
                b.box('red',x,y,z+.49,.13,.13,.98,theta)
                b.box('gold',x,y,z+1,.156,.156,.063,theta)
            if i%2==0:b.box('wine',*pt(t,s,.52),.07,.07,.65,theta)
            for k in (.22,.86):b.rod('red',pt(i/N,s,k),pt((i+1)/N,s,k),.063,8)

def court(g,A,b,p):
    r=g.r
    p['pave']=mat('古砖','aaa697',.84,2.03,.029,0,.39)
    b.box('bank',0,0,-.51,240,240,.92)
    for i in range(-23,24):
        for j in range(54):
            x=i*1.48+.74*(j%2);y=11.6-j*1.1
            b.box(g.rng.choice(['stone','stone','stone','pave']) if abs(x)>3.9 else 'stone',x,y,-.058+r(-.003,.003),1.468,1.089,.126)
    for j in range(29):b.box('white',0,-10.4-j*1.22,.054,6.1,1.207,.102)
    b.box('stone',0,0,.035,39,19.25,.086)
    A.hall(0,0,.08,34,14,6.53,7,'scroll',quality=2)
    plaque(p,'正大光明',0,-7.51,5.59)
    for s in (-1,1):
        A.hall(s*31,-23,.02,23,9,4.63,5,angle=s*pi/2)
        A.hall(s*26,0,.01,15,3.16,3.57,5,'gallery')
        b.box('white',s*37,-14,1.42,.6,85,2.84)
        b.box('tile',s*37,-14,2.88,1.09,85,.28)
        for k in range(19):g.rock(s*r(19,24),r(-10,-4),.46,r(.4,1.59))
        g.tree(s*21.2,-6,0,12.6,'pine',True)
        g.grove(s*41,1,0,9,48,33,13)
    for i in range(82):g.rock(r(-29,32),r(11,20),r(.46,3.2),r(2,5))
    g.grove(0,22,2,51,11,54,13)
    for i in range(5):g.tree(-19+8*i,14,4,r(12,16),'pine',True)
    g.tree(-11,-23,0,13.4,'pine',True)
    g.tree(-22,-17,0,14,'oak',True)
    g.tree(24,-31,0,14,'pine',True)

def build(i):
    p=palette();g=Garden(p);A=Carpenters(p);b=Batch(p)
    if 'water' in SHOTS[i]:
        lake(SHOTS[i]['water'],i==6)
        if i==0:D.objects['水光'].scale.xy=(.757,.612)
    if i==2:court(g,A,b,p)
    else:other(i,g,A,b,p)
    if b.v:b.finish('园林 · 石作与木作')
    g.finish()

def shore(g,A,L,autumn=False):
    g.horizon(L,autumn)
    if L>130:
        for j in range(23):
            a=j*.112-1.23
            g.grove(L*1.20*sin(a),L*1.19*cos(a),1.7,18,12,19,17.6)
    for i in range(-6,7):
        a=i*.245+.047
        A.hall(sin(a)*L*1.13,cos(a)*L*1.13,1.92,18,7.8,4.63,5,'tower' if i%3==1 else 'hall','tile',-a,0)

def landing(b,x,y,w,h):
    n=round(h/.16)
    for j in range(n):
        z=h*(1-j/n)-.008
        b.box('stone',x,y-j*.36,z*.5-.18,w,.36,z+.36)
        for s in (-1,1):
            b.box('white',x+s*(w/2+.17),y-j*.36,z*.5-.12,.35,.36,z+.49)
        b.box('plinth',x,y-.201-j*.36,z-.094,w,.015,.052)

def other(i,g,A,b,p):
    r=g.r
    if i==1:
        shore(g,A,105)
        g.island(0,10,48,34,1.4,3)
        terrace(b,0,-15.8,1.53,40,21)
        landing(b,0,-26.42,9.6,1.53)
        # Main sequence from south to north. The north end of the island faces Houhu.
        for k in range(3):
            A.hall(0,-12.5+20.1*k,1.55,22.8,9.59,4.99,5,'scroll' if k==1 else 'hall','tile',quality=2 if k==0 else 1)
        plaque(p,'圓明園',0,-17.68,5.55)
        for side in (-1,1):
            fence(b,(side*5.2,-26.14),(side*19.97,-26.14),1.53)
            fence(b,(side*19.97,-26.14),(side*19.97,-15.1),1.53,joined=True)
            A.hall(16.33*side,6,1.48,40.6,3.66,3.36,13,'gallery',angle=side*pi/2)
            A.hall(14.27*side,-12.66,1.55,5.01,3.66,3.36,2,'gallery')
            A.hall(27*side,8,1.47,15.6,7.5,4.25,5,'hall' if side<0 else 'tower')
            for j in range(34):
                g.rock(side*r(20,33),r(-16,-8),r(1.18,1.98),r(.54,2.47))
            g.tree(side*22,-14,1.45,12 if side<0 else 9.1,'willow',True)
            g.tree(side*17.1,-18.6,1.56,7,'oak',True)
            g.tree(side*31,-9,1.46,12.4,'pine',True)
            g.grove(32*side,11,1.29,8,24,41,9.6)
            g.grove(side*23,-14,1.69,5,4,8,3)
        g.grove(0,35,1.47,24,6,40,12.8)
        import_model('boat',(-5.42,-35.5,.015),.19)
    elif i==3:
        shore(g,A,54)
        # Two intersecting nine-bay runs with four bent four-bay wings.
        t=17.6
        for d in (0,1):
            terrace(b,0,0,1.32+d*.003,9.33 if d else 44.55,44.55 if d else 9.33)
            A.hall(0,0,1.32+.006*d,39.6,5.31,3.86,9,'scroll',angle=d*pi/2)
        for k in range(4):
            a=k*pi/2;u,v=cos(a),sin(a)
            x=t*u-9.33*v;y=t*v+9.33*u
            terrace(b,x,y,1.305,9.33 if k%2==0 else 25.46,25.46 if k%2==0 else 9.33)
            A.hall(x,y,1.335,17.65,5.33,3.85,4,'scroll',angle=a+pi/2)
            fence(b,(x+4.4*u+11.55*v,y+4.4*v-11.55*u),(x+4.4*u-12.7*v,y+4.4*v+12.7*u),1.33)
        bridge(b,(17,20),(23,64),1.33,.68,2.7)
        bridge(b,(-17,-20),(-24,-65),1.33,.68,2.7)
        for j in range(12):
            theta=j*tau/12
            x,y=57*cos(theta),57*sin(theta)
            g.island(x,y,11,9,1.65,j)
            g.grove(x,y,1.43,7,6,11,9.5)
    elif i==4:
        shore(g,A,235)
        g.island(0,3,29.3,23,1.94,8)
        g.island(-39,23,12.3,11.31,1.63,12)
        g.island(39,-20,12.79,11.92,1.61,4)
        bridge(b,(-19.5,14),(-31.6,21),1.83,.75,2.86)
        bridge(b,(20,-9),(32,-18),1.77,.63,2.94)
        terrace(b,0,-10.65,2.04,20.4,19.6)
        landing(b,0,-20.5,7.8,2.04)
        A.hall(0,2,1.98,25.88,9.8,5.31,7,'hall','green')
        A.hall(0,-13.02,2.05,11.4,4.3,4,3,'gallery','green')
        A.hall(0,15.21,1.94,17.9,6.56,4.169,5,'hall')
        for side in (-1,1):
            A.hall(13*side,-8.5,1.95,9.7,2.79,2.99,4,'gallery','green',side*pi/2)
            A.hall(9*side,-13.14,2.05,6.42,2.83,3,2,'gallery','green')
            A.hall(18*side,1.03,1.94,11.8,5.16,4.42,3,'tower' if side>0 else 'hall','green',side*pi/2)
            fence(b,(side*4.32,-20.31),(side*10.1,-20.31),2.05)
            fence(b,(side*10.1,-20.31),(side*10.1,-15.6),2.05,joined=True)
            g.tree(14.5*side,-10.6,2,7.32,'pine',True)
            g.tree(20*side,-5.65,2,8.36,'willow',True)
            for j in range(30):
                a=r(.02,1.26)
                g.rock(side*27.4*cos(a),3-22.1*sin(a),.72,r(.68,1.53))
            g.grove(17*side,13,1.87,6,4.5,9,7.2)
        A.hall(-39,23,1.64,11.33,5.83,3.86,3)
        A.hall(39,-20,1.64,6.79,6.79,4.12,1,'kiosk','green',.13)
        g.grove(-39,28,1.53,8,3,9,7.54)
        for j in range(16):g.rock(39+r(-8,8),-27+r(-1.6,1.6),.67,r(.41,1.46))
        for x,y in ((43,-16),(34,-15),(45,-21)):g.tree(x,y,1.61,r(4,7.4),'pine',True)
    elif i==5:
        shore(g,A,142)
        g.island(0,53,96,43,2.22,1)
        terrace(b,0,20,3.1,78,39)
        # Three double-eaved pavilions framed by the nine towers of the rear courtyards.
        for k in (-1,0,1):
            x=26*k;Y=-10 if k else -20;z=3.43 if k else 3.87
            terrace(b,x,(Y+7)/2,z,18.55,21-Y)
            terrace(b,x,Y,z+.17,20.4,19)
            landing(b,x,Y-9.64,6.1,z+.17)
            A.hall(x,Y,z+.17,12.22,12.22,5.32 if k else 5.69,3,'pavilion','amber',quality=2)
            for side in (-1,1):
                fence(b,(x+side*3.54,Y-9.42),(x+side*10.01,Y-9.42),z+.17)
                fence(b,(x+side*10.01,Y-9.42),(x+side*10.01,Y+9),z+.17,joined=True)
                fence(b,(x+side*9.11,Y+9),(x+side*9.11,.71),z)
            A.hall(x,(Y+8)/2,z,9-Y,4.5,3.77,round((9-Y)/3.5),'gallery','amber',pi/2)
        for row in range(3):
            for col in (-1,0,1):
                y=11+row*17.6;x=col*25.8
                h=4+row*2.05+(1 if col==0 else 0)
                terrace(b,x,y,h,25.76,18.01)
                A.hall(x,y,h,16 if col else 21,9.75,4.94+.4*row+(.55 if not col else 0),5,'tower','amber')
        for side in (-1,1):
            terrace(b,side*45,18,2.31,11.86,28.8)
            fence(b,(side*39.08,3.68),(side*50.87,3.68),2.31)
            for j in range(11):g.rock(side*r(49,54),r(3,6),.43,r(.6,1.94))
            A.hall(side*45,19,2.31,24,6.46,4.62,5,'hall','amber',side*pi/2)
            g.grove(side*65,38,2.13,24,26,94,12.52)
            for j in range(8):g.tree(side*r(38,56),r(12,26),2.31,r(7.3,13.9),'pine',j<3)
            for j in range(45):g.rock(side*r(40,67),r(12,21),1.01,r(1,3))
        g.grove(0,69,2.16,63,14,99,15.5)
    elif i==6:
        import_model('western');jets=import_model('jets');jets.pass_index=2
        for side in [-1,1]:
            for k in range(4):
                for x in (18.57,26.29):
                    for z in (1.04,2.36,3.79):
                        g.tree(side*x,-6-k*7.1,z,2.08 if z<3 else 1.64,'shrub')
        b.box('grass',0,0,-.41,250,228,.78)
        for side in (-1,1):
            g.grove(side*40,1,0,10,35,62,14)
            for k in range(9):g.tree(side*r(25,30),r(-14,7),0,r(9,17),'pine',k<4)
        g.grove(0,25,0,43,14,77,16)
    elif i==7:
        shore(g,A,98,True)
        g.island(6,20,28,31,1.77,6)
        g.island(-61,2,26,32,1.43,3)
        g.island(52,17,19,23,1.53,1)
        # Seven bays to a side, the two halls joined by two cross-wings.
        for y in (-1.6,17.6):
            A.hall(6,y,1.78,28.64,8.7,5.03,7,'hall','tile',quality=2 if y<0 else 1)
        for side in (-1,1):
            A.hall(6+side*8.45,8,1.77,10.73,4.15,3.84,3,'gallery',angle=pi/2)
        terrace(b,6,-8,1.81,31.67,7.57)
        landing(b,5.1,-11.97,7.51,1.81)
        for x,X in [(-9.7,.97),(9.2,21.62)]:fence(b,(x,-11.65),(X,-11.65),1.81)
        bridge(b,(-41,1.65),(-15,1.65),1.51,.11,4.88)
        A.hall(-28.2,1.65,1.56,22.5,3.58,3.45,5,'gallery')
        for j in range(28):
            a=-39.4+j*.823
            b.rod('wood',(a,-.51,-.51),(a,-.51,1.93),.128,8)
        g.grove(-57,1,1.34,19,21,57,11.2,True)
        g.grove(6,35,1.55,16,14,52,12.54,True)
        g.grove(50,15,1.35,14,14,35,11.76,True)
        for x,y,h,kind in ((-14,-5,13,'maple'),(-10,-10,9,'amber'),(-18,6,14,'pine'),(23,-6,11,'maple'),(18,-10,8.6,'maple'),(28,7,14,'amber'),(-39,-8,14,'amber'),(-42,-12,14,'maple')):
            g.tree(x,y,1.71,h,kind,True)
        for x in (-16,24,-41):g.grove(x,-6,1.47,4,5,13,4.57,True)
        for j in range(98):
            side=g.rng.choice([-1,1]);x=r(10,19)*side+6
            g.rock(x,r(-12.1,-9.6),.79,r(.47,1.63))
        import_model('boat',(-9.8,-25,.035),-.19)
    else:
        from overview import panorama
        panorama(g,A,b,p)
