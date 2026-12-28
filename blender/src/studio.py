# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Native Blender helpers. All dimensions are in metres and north is positive Y."""
from pathlib import Path
from math import sin,cos,pi,tau,sqrt,atan2,exp
from mathutils import Vector as V
import random
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
C=bpy.context
D=bpy.data

def rgb(hexcolor):
    return tuple((int(hexcolor[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)

def link_obj(data,name,at=(0,0,0)):
    ob=D.objects.new(name,data)
    C.scene.collection.objects.link(ob)
    ob.location=at
    return ob

def look(ob,p):
    ob.rotation_euler=(V(p)-ob.location).to_track_quat('-Z','Y').to_euler()

def prepare(shot,samples,width):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=C.scene
    S.render.engine='CYCLES'
    p=C.preferences.addons['cycles'].preferences
    p.compute_device_type='METAL';p.refresh_devices()
    for device in p.devices:device.use=device.type=='METAL'
    cy=S.cycles
    cy.device='GPU';cy.samples=samples;cy.max_bounces=3;cy.diffuse_bounces=1
    cy.glossy_bounces=2;cy.transparent_max_bounces=3;cy.volume_bounces=0
    cy.sample_clamp_indirect=3.5;cy.use_adaptive_sampling=False;cy.use_denoising=True
    cy.denoising_prefilter='FAST'
    if hasattr(cy,'denoising_use_gpu'):cy.denoising_use_gpu=True
    S.render.use_persistent_data=True
    S.render.fps=24;S.render.resolution_x=width;S.render.resolution_y=width*9//16
    S.render.resolution_percentage=100
    S.render.image_settings.file_format='PNG';S.render.image_settings.compression=12
    S.view_settings.view_transform='AgX'
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=shot['exposure']
    cam=link_obj(D.cameras.new('Lens'),'御园 | Camera',shot['eye'])
    cam.data.lens=shot['lens'];cam.data.clip_end=13000;cam.data.clip_start=.10;S.camera=cam
    look(cam,shot['aim'])
    S.world=D.worlds.new('京西天光')
    S.world.use_nodes=True
    nt=S.world.node_tree
    sun=V(shot['sun']).normalized()
    sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='MULTIPLE_SCATTERING'
    sky.sun_elevation=atan2(sun.z,sqrt(sun.x**2+sun.y**2))
    sky.sun_rotation=atan2(sun.x,sun.y)
    sky.sun_disc=False
    if hasattr(sky,'aerosol_density'):sky.aerosol_density=1.35
    bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
    nt.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.30
    data=D.lights.new('斜阳','SUN');obj=link_obj(data,'斜阳',sun*200);look(obj,(0,0,0))
    data.energy=7.8 if sun.z>.36 else 6.0;data.angle=.014
    data.color=(1.,.71+.29*sun.z,.46+.52*sun.z)
    return S

def mat(name,base,rough=.68,scale=2.1,dist=.012,metal=0,variation=.28,vertex=False,foliage=False):
    if name in D.materials:return D.materials[name]
    m=D.materials.new(name);m.use_nodes=True
    nt=m.node_tree;create=nt.nodes.new
    def wire(a,b):nt.links.new(a,b)
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    c=rgb(base);m.diffuse_color=c
    bs.inputs['Base Color'].default_value=c
    if vertex:
        attr=create('ShaderNodeVertexColor');attr.layer_name='Color'
        color=attr.outputs[0]
    else:
        col=create('ShaderNodeRGB');col.outputs[0].default_value=c;color=col.outputs[0]
    if scale:
        coord=create('ShaderNodeNewGeometry')
        noise=create('ShaderNodeTexNoise')
        wire(coord.outputs['Position'],noise.inputs[0]);noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=5;noise.inputs['Roughness'].default_value=.69
        ramp=create('ShaderNodeMapRange')
        for i,v in enumerate((.26,.74,1-variation,1+variation),1):ramp.inputs[i].default_value=v
        wire(noise.outputs[0],ramp.inputs[0])
        mult=create('ShaderNodeVectorMath');mult.operation='SCALE'
        wire(color,mult.inputs[0]);wire(ramp.outputs[0],mult.inputs['Scale']);color=mult.outputs[0]
        if dist:
            bump=create('ShaderNodeBump');bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=dist
            wire(noise.outputs[0],bump.inputs['Height']);wire(bump.outputs[0],bs.inputs['Normal'])
    wire(color,bs.inputs['Base Color'])
    if name in ('red','wine','jade','tile','amber','green','blue','beam','jasper','glass','gold','ivory','aqua'):
        lacquer = name in ('red','wine','amber','green','jasper','glass')
        bs.inputs['Coat Weight'].default_value=.32 if lacquer else .13
        bs.inputs['Coat Roughness'].default_value=.19 if lacquer else .29
        bs.inputs['Specular IOR Level'].default_value=.41
    if name in ('gold','gilt','vermilion','ochre','azurite','malachite'):
        bs.inputs['Emission Color'].default_value=c
        bs.inputs['Emission Strength'].default_value=.21 if name in ('gold','gilt') else .13
    if foliage:
        bs.inputs['Specular IOR Level'].default_value=.18
        trans=create('ShaderNodeBsdfTranslucent');wire(color,trans.inputs[0])
        mix=create('ShaderNodeMixShader');mix.inputs[0].default_value=.26
        wire(bs.outputs[0],mix.inputs[1]);wire(trans.outputs[0],mix.inputs[2])
        wire(mix.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    return m

def palette():
    return {k:mat(k,*v) for k,v in {
       'bark':('473429',.92,4,.052),'red':('94251b',.33,5,.0035,0,.32),
       'wine':('682015',.38,5,.004),'wood':('50372a',.69,5,.014),
       'beam':('12455a',.44,6,.004),'blue':('18375d',.51,8,.003),
       'jade':('12817a',.43,5,.004),'gold':('eaba61',.285,11,.002,.59),
       'tile':('38424b',.37,7,.012,0,.38),'amber':('c78221',.24,4.8,.003,0,.16),
       'green':('166355',.267,5.9,.006),'clay':('635e56',.67,6,.023),
       'paper':('d5be8a',.68,9,.004),'shadow':('1a1c1b',.8,0),
       'stone':('b5aea0',.78,9,.023,0,.31),'white':('ded9ca',.64,3.9,.018),
       'plinth':('91897a',.89,2.6,.04,0,.48),'rock':('6f705f',.92,3,.12,0,.82),
       'moss':('515335',.97,4,.083,0,.72),'grass':('647632',.84,3.6,.039,0,.84),
       'wet':('555546',.49,3,.065,0,.59),'bank':('6a593d',.93,3.8,.093,0,.74),
       'gilt':('dfae59',.285,19,.0016,.57,.18),'vermilion':('992c1c',.38,8,.002,0,.24),
       'ochre':('bd6424',.4,8,.002,0,.24),'azurite':('1a5184',.48,6,.003,0,.28),
       'malachite':('26847a',.47,7,.004,0,.26),'pale':('eed7a1',.36,9,.003,0,.18),
       'ink':('101b24',.4,10,.003,0,.22),'slate':('434441',.76,9,.016),
       'hill':('384b3a',.95,.18,.68,0,.48),
    }.items()}

def mesh(name,verts,faces,materials,indices=None,colors=None,smooth=False):
    geo=D.meshes.new(name)
    geo.from_pydata(verts,[],faces)
    for m in materials:geo.materials.append(m)
    if indices is not None:geo.polygons.foreach_set('material_index',np.asarray(indices,dtype=np.int32))
    if colors is not None:
        attr=geo.color_attributes.new(name='Color',domain='POINT',type='FLOAT_COLOR')
        attr.data.foreach_set('color',np.asarray(colors,dtype=np.float32).reshape(-1))
    if smooth:geo.polygons.foreach_set('use_smooth',np.ones(len(geo.polygons),dtype=bool))
    geo.update()
    return geo

class Batch:
    def __init__(self,pal):
        self.pal=pal;self.v=[];self.f=[];self.idx=[];self.keys={}
    def push(self,material,verts,faces):
        j=len(self.v);k=self.keys.setdefault(material,len(self.keys))
        self.v.extend(verts)
        for f in faces:
            self.f.append(tuple(j+i for i in f));self.idx.append(k)
    def quad(self,m,a,b,c,d):
        i=len(self.v);self.v.extend((a,b,c,d));self.f.append((i,i+1,i+2,i+3))
        self.idx.append(self.keys.setdefault(m,len(self.keys)))
    def box(self,m,x,y,z,w,d,h,angle=0):
        a=w*.5;b=d*.5;c=h*.5;cs=cos(angle);sn=sin(angle)
        verts=[(x+i*cs-j*sn,y+i*sn+j*cs,z+k) for k in (-c,c) for i,j in ((-a,-b),(a,-b),(a,b),(-a,b))]
        self.push(m,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def rod(self,m,A,B,r,n=7,r2=None):
        a,b=V(A),V(B);axis=(b-a).normalized()
        if not axis.length:return
        u=axis.orthogonal().normalized();v=axis.cross(u)
        d=[u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
        if r2 is None:r2=r
        self.push(m,[a+r*q for q in d]+[b+r2*q for q in d],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,n*2))])
    def data(self,name):
        return mesh(name,self.v,self.f,[self.pal[k] for k in self.keys],self.idx)
    def finish(self,name,at=(0,0,0),rot=0):
        o=link_obj(self.data(name),name,at);o.rotation_euler.z=rot
        return o

def import_model(name,at=(0,0,0),angle=0):
    with open(WORK/(name+'.bin'),'rb') as f:
        n,nf=np.fromfile(f,'<u4',2)
        v=np.fromfile(f,'<f4',n*3).reshape(-1,3)[:,[0,2,1]];v[:,1]*=-1
        c=np.fromfile(f,'<f4',n*3).reshape(-1,3)
        idx=np.fromfile(f,'<u4',nf*3).reshape(-1,3)
    m=mat(name,'ffffff',.21 if name=='jets' else .52,4,.015,0,.32,vertex=True)
    if name=='jets':
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Transmission Weight'].default_value=.65;bs.inputs['IOR'].default_value=1.333
    g=mesh(name,v.tolist(),idx.tolist(),[m],colors=np.column_stack((c,np.ones(n))))
    if name=='western':
        # Separate the patinated metal from the pale masonry.
        br=mat('铜饰','ffffff',.31,41,.0033,.79,.54,vertex=True)
        nt=br.node_tree
        p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        fine=nt.nodes.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=238
        nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Position'],fine.inputs[0])
        range_=nt.nodes.new('ShaderNodeMapRange')
        for j,a in enumerate((.22,.71,.21,.405),1):range_.inputs[j].default_value=a
        nt.links.new(fine.outputs[0],range_.inputs[0]);nt.links.new(range_.outputs[0],p.inputs['Roughness'])
        g.materials.append(br)
        col=c[idx[:,0]]
        bronze=(col[:,0]>.024)&(col[:,0]>col[:,1]*1.2)&(col[:,0]<.48)&(col[:,2]<.11)
        g.polygons.foreach_set('material_index',bronze.astype('i'))
        g.polygons.foreach_set('use_smooth',bronze)
        g.update()
    obj=link_obj(g,name,at);obj.rotation_euler.z=angle
    return obj
