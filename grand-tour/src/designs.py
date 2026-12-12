"""Individual set plans. Coordinates are in metres, positive Y to the rear of each view."""
from sets import *
from math import hypot
from pathlib import Path

def camera(i):
    x,y,z,X,Y,Z,F,S,A=views[i]
    return dict(eye=(x,y,z),aim=(X,Y,Z),lens=F,sun=(S,-.53,A),exposure=-.39-.36*A,water=1.81 if i==61 else .4 if i in [49,53] else 0)

def landscape(i):
    p=palette()
    for k,c in dict(lime='e4d8ba',peony='c02944',rose='fe95aa',cream='fff4dd',reeds='8a9132',leaf='426e38',
                    grain='c6a347',straw='927043',eau='478565',bronze='725237',lapis='25507a',brick='73332b').items():
        p[k]=mat(k,c,.72,3,.013,0,.31)
    g=Garden(p);r=g.r;choice=g.rng.choice;g.rng.seed(i*977)
    A=Carpenters(p);b=Batch(p)
    if 49<=i<=56:
        from europe import buildings
        buildings(i,g,b,p)
        if i in [49,53]:
            lake(.4,True)
            R=8.14 if i==49 else 9.41
            ob=D.objects['水光']
            ob.scale.x=R/9.43;ob.scale.y=R/7.59;ob.location.y=13*ob.scale.y-12
        b.finish('西洋楼');g.finish()
        return
    lake()
    autumn=i in [8,11,16,21,24,27,31,33,44,48,54,60,63]
    g.horizon(120,autumn,True)
    def H(x,y,w=15,d=7,h=4.45,n=5,style='hall',tile='tile',a=0,z=1.54,q=1):
        b.box('plinth',x,y,z/2-.16,w+2.4,d+2.46,z+.31,a)
        return A.hall(x,y,z,w,d,h,n,style,tile,a,q)
    def K(x,y,s=5.3,z=1.56,a=0,tile='tile',h=3.57):
        return H(x,y,s,s,h,1,'kiosk',tile,a,z)
    def G(x,y,X,Y,z=1.53,d=2.3,h=2.96):
        L=hypot(X-x,Y-y);H((x+X)/2,(y+Y)/2,L,d,h,round(L/3.35) or 1,'gallery','tile',atan2(Y-y,X-x),z)
    def wall(x,y,X,Y,z=1.53,h=2.17,c='lime'):
        length=hypot(X-x,Y-y);a=atan2(Y-y,X-x)
        for zz,w,m,dh in [(h*.5,.49,c,h),(h,.82,'tile',.18),(.18,.55,'stone',.43),(h+.174,.31,'tile',.2)]:
            b.box(m,(x+X)/2,(y+Y)/2,z+zz,length,w,dh,a)
    def base(x,y,w,d,z=1.52):terrace(b,x,y,z,w,d)
    def quay(w,Y=-12,z=1.53,x=0,s=5):
        base(x,(Y+8)*.5,w,8-Y,z);landing(b,x,Y-.16,s,z)
        for sign in (-1,1):fence(b,(x+sign*(s/2+.46),Y+.2),(x+sign*(w/2-.15),Y+.2),z)
    def B(x,y,X,Y,w=2.6,z=1.38,h=.85):bridge(b,(x,y),(X,Y),z,h,w)
    def trees(x,y,rx=7,ry=6,n=11,h=10,z=1.4,fall=autumn):
        g.grove(x,y,z,rx,ry,n,h,fall)
    def T(x,y,h=9,k='pine',z=1.47):
        g.tree(x,y,z,h,k,True)
    def rocks(x,y,rx=4,ry=2,n=13,size=1,z=1.5):
        for _ in range(n):
            xx=x+r(-rx,rx);yy=y+r(-ry,ry)
            g.rock(xx,yy,z,r(.34,1.62)*size)
            if r(0,1)<.39:g.reeds(xx,yy,z,r(.4,.98))
    def island(x,y,rx,ry,z=1.51):g.island(x,y,rx,ry,z,i+x+y)
    def grove(x,y,w,d,z=1.51):
        island(x,y,w,d,z)
        trees(x,y,.79*w,.76*d,int(w*1.42),10,z)
    def backdrop(height=11):
        # Uneven wooded banks and more distant slopes.
        for j in range(11):
            x=(j-5)*22;y=r(53,85);w=r(20,28)
            trees(x,y,17,8,17,height*r(.8,1.58),1)
            b.box('hill',x,y,-3.2,42,24,8.64,.1*sin(j))
            for j1 in range(14):g.rock(x-19+2.79*j1,y-11.42,1.14,2.52)
        for k in range(6):
            a=r(.18,2.84);xx=108*cos(a);yy=108*sin(a)
            H(xx,yy,r(10,21),7,4.25,5,'tower' if k==0 else 'hall','tile',a-pi/2,1,0)
    def bank(front=-11,width=49):
        island(0,front+31,width,31)
        trees(0,front+54 if i not in [17,24,26] else 45,31,5,28,13)
        for side in (-1,1):
            trees(side*width*.72,front+24,7,11,14,11)
    def court(x,y,w=26,d=22,openfront=False,z=1.52):
        base(x,y,w,d,z)
        for sign in (-1,1):
            G(x+sign*(w*.48),y-d*.45,x+sign*(w*.48),y+d*.47,z)
            if not openfront:wall(x+4*sign,y-d*.49,x+sign*w*.47,y-d*.49,z)
        if not openfront:H(x,y-d*.49,6.7,3.15,3.16,3,'gallery','tile',0,z)
    def bed(x,y,rx,ry,h=.84,cols=('rose','cream','peony')):
        for k in range(int(rx*ry*3.4)+1):
            xx=x+r(-rx,rx);yy=y+r(-ry,ry)
            g.tree(xx,yy,1.55,r(.58,1.15)*h,'shrub')
            for j in range(9):
                px=xx+r(-.52,.52)*h;py=yy+r(-.41,.41)*h
                zz=1.56+r(.62,1.07)*h
                b.rod('leaf',(xx,yy,1.52),(px,py,zz),.011,4)
                col=choice(cols)
                for a in range(7):
                    t=a*tau/7
                    b.rod(col,(px,py,zz-.038),(px+.071*cos(t),py+.071*sin(t),zz+.045),.024,5,.057)
                b.rod('grain',(px,py,zz),(px,py,zz+.079),.023,5)
    def bloom(x,y,h=7,k='rose',z=1.5):
        # Cold-season blossoms on a spreading deciduous crown.
        data=g.tree_mesh('oak',True,1)
        a=r(0,tau)
        ob=link_obj(data[0],'花枝',(x,y,z));ob.rotation_euler.z=a;ob.scale=(h*.112,h*.112,h*.09)
        if k not in blossoms:
            m=data[1].copy();m.materials.clear()
            for v in [k,k,'cream','rose']:m.materials.append(p[v])
            m.polygons.foreach_set('material_index',np.random.default_rng(i).integers(0,4,len(m.polygons),dtype='i'))
            blossoms[k]=m
        leaves=link_obj(blossoms[k],'飘花',(x,y,z));leaves.rotation_euler.z=a;leaves.scale=ob.scale
    blossoms={}
    def lotus(x,y,w,d,n=245):
        for j in range(n):
            a=r(0,tau);f=r(.02,1)**.5;px=x+f*cos(a)*w;py=y+f*sin(a)*d
            z=r(.032,.38);R=r(.15,.43);col=choice(('leaf','moss','eau','leaf'))
            b.rod('leaf',(px,py,-.15),(px,py,z),.014,4)
            def point(a):return(px+R*cos(a),py+R*sin(a),z+.047+.075*cos(a*3)+.066*sin(a*.5))
            for k in range(13):b.push(col,[(px,py,z),point(k*.44),point((k+1)*.44)],[(0,1,2)])
            if j%6:continue
            h=r(.5,1.18);b.rod('leaf',(px,py,z),(px,py,h),.014,5)
            for k in range(13):
                a=k*2.4;v=V((px,py,h));u=V((.19*cos(a),.19*sin(a),.15))*(1.-k*.045);L=V((.067*sin(a),-.067*cos(a),.0))
                b.quad('rose' if k<8 else 'cream',v,v+u*.56-L,v+u+V((0,0,k*.011)),v+u*.56+L)
            b.rod('grain',(px,py,h),(px,py,h+.13),.034,6,.045)
    def field(x,y,w,d,gold=False):
        b.box('bank',x,y,.42,w,d,2)
        for m in range(6):
            xx=x+w*(m/6-.5)+w/12
            b.box('grain' if gold else 'reeds',xx,y,1.41,w/6-.39,d-.25,.11)
            for j in range(int(w*d*1.26)):
                a=xx+r(-1,1)*(w/12-.22);c=y+r(-1,1)*(d*.5-.14)
                b.rod(choice(('grain','straw','grain') if gold else ('reeds','grass','leaf')),(a,c,1.42),(a+.21,c-.09,r(1.77,2.12)),.061,3,.016)
    def pagoda(x,y,n=3,z=1.55,s=1):
        for j in range(n):
            w=(6.15-.51*j)*s
            A.hall(x,y,z+j*4.33*s,w,w,3.46*s,3,'hall' if j<n-1 else 'kiosk','green' if j==n-1 else 'tile',0,1)
        zz=z+((n-1)*4.33+5)*s
        b.rod('gold',(x,y,zz),(x,y,zz+3.3*s),.28*s,10,.027)
    def arch(x,y,n,w,d,h,rise):
        def top(u):return h+rise*max(0,1-(2*u/n)**2)
        for j in range(n):
            A0=j-n*.5
            for k in range(26):
                u=A0+k/26;v=A0+(k+1)/26
                def vous(t):
                    x1=x+t*w
                    archH=-.35+(top(A0+.5)-.53)*sqrt(max(0.,1-((t-A0-.5)*2.18)**2))
                    return [(x1,y+s*d/2,z) for s in [-1,1] for z in [archH,top(t)]]
                b.push('plinth' if k%3==0 else 'stone',vous(u)+vous(v),[(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)])
                for sign in (-1,1):
                    a=V((x+u*w,y+sign*d/2,top(u)));c=V((x+v*w,y+sign*d/2,top(v)))
                    if k%5==0:b.rod('white',a,a+V((0,0,1.03)),.122,7)
                    for zz in [0,.31,.87]:b.rod('white',a+V((0,0,zz)),c+V((0,0,zz)),.074 if zz else .138,7)
    backdrop()
    exec(plans[i])
    if b.v:b.finish('台基 · 园景')
    g.finish()

plans={};views={}
def take(i,view,model):
    views[i]=view;plans[i]=model
for filename in sorted(Path(__file__).parent.glob('book*.py')):
    exec(filename.read_text())
