# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender/Cycles procedural finishes. Distances in metres, no external maps."""
import bpy
from studio import link_obj,look
from materials import surface,srgb

D=bpy.data

def finishes():
    def p(name,colors,scale,rough,metal=0,coat=0,height=.00065):
        if name in D.materials:surface(name,colors.split(),scale,rough,metal,coat,height)
    p('金书','cb8433 f3be63 ffde96',(23,16,25),(.196,.36),.938,.066)
    p('乌漆','0c0908 181312 241d18',(4,24,85),(.24,.38),.012,.33,.00026)
    if '乌漆' in D.materials:
        lacquer=next(n for n in D.materials['乌漆'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        lacquer.inputs['Specular IOR Level'].default_value=.264
        lacquer.inputs['Coat Weight'].default_value=.153
        lacquer.inputs['Coat Roughness'].default_value=.315
    for k in ('gold','gilt'):p(k,'ac6e29 e6af57 f7cf81',(22,19,28),(.28,.47),.89,.051)
    p('wood','371d12 58311c 824426',(82,56,4.5),(.38,.62),0,.136,.0013)
    p('wine','48150b 6b1f12 842c1c',(7,17,106),(.31,.51),0,.19)
    p('red','731f12 972b19 b13a23',(69,48,5),(.30,.48),0,.245)
    p('paper','baa577 c7b07f d7c994',(87,34,71),(.66,.86))
    for key in ('beam','blue','jade','malachite','azurite','vermilion','ochre','pale','ink'):
        if key not in D.materials:continue
        color=D.materials[key].diffuse_color
        tones=[''.join('%02x'%int(255*min(1,c**(1/2.2)*k)) for c in color[:3]) for k in (.75,.949,1.145)]
        surface(key,tones,(7,38,101),(.407,.649),0,.079,.00083)
    for name,colors in [('tile','202832 384650 56626a'),('green','073a36 116254 348972'),('amber','86440e c57a1e e7a845'),('clay','3b3935 62554b 847665')]:
        p(name,colors,(6,4,12),(.34,.59) if name in ('tile','clay') else (.20,.355),0,.12 if name in ('tile','clay') else .44,.00114)
    for k,colors in [('white','aaa59a d5cebf e5dfce'),('stone','948e86 b8b4ab d2caba'),('古砖','777573 94928c b4b0a3'),('plinth','686761 89877f b0ab9d'),('wet','2b352d 434e41 726f58'),('lime','aea697 dad2bc ece6d5')]:
        p(k,colors,(2.6,3.2,6.8),(.31,.56) if k=='wet' else (.56,.86),0,0,.0038)
    if '紫檀' in D.materials:p('紫檀','27130b 4a2011 6b3316',(61,54,4),(.36,.54),0,.15)
    p('bark','231d17 4a3726 665445',(8,9,1.6),(.64,.92),0,0,.016)
    p('rock','3c433b 787969 a1a08c',(2.31,1.62,3.1),(.58,.91),0,0,.034)
    p('bank','403a27 645136 8d7d5c',(2.1,2.1,4.8),(.59,.91),0,0,.026)
    p('grass','37421a 637235 778341',(3.6,3.4,1.6),(.73,.95),0,0,.024)
    p('moss','2a371c 4c5629 646d36',(5,5,4),(.76,.95),0,0,.016)
    p('leaf','283517 476229 76903b',(7,12,7),(.48,.76),0,0,.0013)
    p('straw','755131 9e7543 b99a67',(6,22,41),(.61,.87),0,0,.011)
    for k in ('红棂','棂边','檀红 · 直纹','檀红 · 横纹','夹纱窗纸','朱漆 · 大柱','鎏金铜','古铜','stone','plinth','古砖','white','green','tile'):
        if k not in D.materials:continue
        tree=D.materials[k].node_tree
        for tc in [n for n in tree.nodes if n.type=='TEX_COORD']:
            geo=tree.nodes.new('ShaderNodeNewGeometry');geo.location=(-1360,135)
            for link in list(tc.outputs['Object'].links):tree.links.new(geo.outputs['Position'],link.to_socket)
            tree.nodes.remove(tc)

def node(g,kind,x,y,title=''):
    n=g.nodes.new('ShaderNode'+kind);n.location=(x,y);n.label=title
    return n

def mapped(g,src,x,y,limits):
    n=node(g,'MapRange',x,y)
    g.links.new(src,n.inputs[0])
    for j,val in enumerate(limits,1):n.inputs[j].default_value=val
    return n.outputs[0]

def leaf_light():
    for k in ['透光花瓣','叶脉','叶色','花信 · 春杏','沙盘·远景']:
        if k not in D.materials:continue
        g=D.materials[k].node_tree
        bs=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
        # Retain the artist's vertex colours. Rest coordinates move with the leaves.
        gen=node(g,'TexCoord',-1270,-640)
        pores=node(g,'TexNoise',-1030,-640,'叶面蜡质起伏')
        pores.inputs['Scale'].default_value=1.4 if k=='沙盘·远景' else 32
        pores.inputs['Detail'].default_value=2.3
        g.links.new(gen.outputs['Object'],pores.inputs[0])
        relief=node(g,'Bump',-493,-949)
        relief.inputs['Distance'].default_value=.052 if k=='沙盘·远景' else .00052
        relief.inputs['Strength'].default_value=.36
        g.links.new(pores.outputs[0],relief.inputs['Height']);g.links.new(relief.outputs[0],bs.inputs['Normal'])
        lo,hi=(.72,.97) if k=='沙盘·远景' else (.39,.68)
        rough=mapped(g,pores.outputs[0],-537,-656,(.3,.68,lo,hi))
        g.links.new(rough,bs.inputs['Roughness'])
        if k!='沙盘·远景':
            bs.inputs['Sheen Weight'].default_value=.105
            bs.inputs['Specular IOR Level'].default_value=.22
    if 'hill' in D.materials:
        g=D.materials['hill'].node_tree
        bs=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
        dist=node(g,'CameraData',-1090,-390,'远山空气透视')
        f=mapped(g,dist.outputs['View Distance'],-818,-390,(120,891,.07,.82))
        mix=node(g,'MixRGB',-342,-455)
        g.links.new(f,mix.inputs[0]);g.links.new(bs.inputs[0].links[0].from_socket,mix.inputs[1])
        mix.inputs[2].default_value=srgb('9fb4c2');g.links.new(mix.outputs[0],bs.inputs[0])

def drift(socket,first,last,velocity):
    for f in (first,last):
        socket.default_value=tuple(v*f/24 for v in velocity)
        socket.keyframe_insert('default_value',frame=f)

def water(first,last,near=True,material=None):
    g=(material or D.materials['湖面']).node_tree;g.nodes.clear()
    link=g.links.new
    pos=node(g,'NewGeometry',-1380,136).outputs['Position']
    factor=14 if not near else 1
    prev=None
    for j,(stretch,velocity,depth) in enumerate([((.67,1.78,1),(-.18,-.096,0),.038),((4.1,8.4,1),(-.48,.26,0),.0045)]):
        y=400-610*j
        uv=node(g,'VectorMath',-1110,y);uv.operation='MULTIPLY'
        link(pos,uv.inputs[0]);uv.inputs[1].default_value=tuple(x/factor for x in stretch)
        motion=node(g,'VectorMath',-904,y,'风纹平移' if j else '湖面主波');motion.operation='ADD'
        link(uv.outputs[0],motion.inputs[0]);drift(motion.inputs[1],first,last,velocity)
        noise=node(g,'TexNoise',-660,y);noise.noise_dimensions='4D'
        link(motion.outputs[0],noise.inputs['Vector'])
        noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=2.3
        noise.inputs['Roughness'].default_value=.52;noise.inputs['Distortion'].default_value=.16
        for f in (first,last):
            noise.inputs['W'].default_value=f/24*(.12 if not j else .37)
            noise.inputs['W'].keyframe_insert('default_value',frame=f)
        bump=node(g,'Bump',-373+j*249,y-174)
        bump.inputs['Distance'].default_value=depth*factor;bump.inputs['Strength'].default_value=.53 if near else .32
        link(noise.outputs[0],bump.inputs['Height'])
        if prev:link(prev,bump.inputs['Normal'])
        else:major=noise.outputs[0]
        prev=bump.outputs['Normal']
    mix=node(g,'MixRGB',-273,592)
    mix.inputs[1].default_value=srgb('173936' if near else '194142')
    mix.inputs[2].default_value=srgb('295149' if near else '3b675e')
    link(major,mix.inputs[0])
    bs=node(g,'BsdfPrincipled',150,370,'水面 · 有效深水色')
    link(mix.outputs[0],bs.inputs[0]);link(prev,bs.inputs['Normal'])
    link(mapped(g,major,-111,283,(.2,.8,.033,.105)),bs.inputs['Roughness'])
    bs.inputs['IOR'].default_value=1.333
    link(bs.outputs[0],node(g,'OutputMaterial',467,370).inputs[0])
    for fc in g.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'

def sky(s,first,last):
    g=s.world.node_tree
    env=next(n for n in g.nodes if n.type=='TEX_SKY')
    bg=next(n for n in g.nodes if n.type=='BACKGROUND')
    env.location=(-482,640);bg.location=(504,222)
    next(n for n in g.nodes if n.type=='OUTPUT_WORLD').location=(740,222)
    uv=node(g,'TexCoord',-1555,123).outputs['Generated']
    stretch=node(g,'VectorMath',-1345,123);stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(3.7,4.2,8.1);g.links.new(uv,stretch.inputs[0])
    offset=node(g,'VectorMath',-1121,134,'高云 · 随风缓移');offset.operation='ADD'
    g.links.new(stretch.outputs[0],offset.inputs[0]);drift(offset.inputs[1],first,last,(-.009,-.002,.0004))
    cloud=node(g,'TexNoise',-896,126)
    g.links.new(offset.outputs[0],cloud.inputs[0])
    cloud.inputs['Scale'].default_value=1.21;cloud.inputs['Detail'].default_value=6;cloud.inputs['Distortion'].default_value=.19
    mask=mapped(g,cloud.outputs[0],-621,63,(.476,.671,0,.71))
    veil=node(g,'MixRGB',248,233,'大气散射与云层')
    g.links.new(mask,veil.inputs[0]);g.links.new(env.outputs[0],veil.inputs[1])
    veil.inputs[2].default_value=(2.76,2.89,3.06,1)
    g.links.new(veil.outputs[0],bg.inputs[0])
    bg.inputs[1].default_value=.329

def patina():
    # Replace per-face moss assignments by a continuous world-space layer.
    if 'rock' not in D.materials:return
    g=D.materials['rock'].node_tree;link=g.links.new
    bs=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
    geo=node(g,'NewGeometry',-1440,1420)
    noise=node(g,'TexNoise',-1180,1475,'岩隙 · 绕过网格接缝')
    noise.inputs['Scale'].default_value=2.77;noise.inputs['Detail'].default_value=6.2
    noise.inputs['Roughness'].default_value=.726
    link(geo.outputs['Position'],noise.inputs[0])
    normal=node(g,'SeparateXYZ',-1180,1090)
    link(geo.outputs['Normal'],normal.inputs[0])
    slope=node(g,'Math',-933,1271);slope.operation='MULTIPLY_ADD'
    link(normal.outputs['Z'],slope.inputs[0]);slope.inputs[1].default_value=.163;link(noise.outputs[0],slope.inputs[2])
    mask=mapped(g,slope.outputs[0],-741,1480,(.588,.743,0,.88))
    mix=node(g,'MixRGB',-499,1426,'石苔 · 朝上面渐密')
    link(mask,mix.inputs[0]);link(bs.inputs[0].links[0].from_socket,mix.inputs[1]);mix.inputs[2].default_value=srgb('455229')
    pos=node(g,'SeparateXYZ',-927,905);link(geo.outputs['Position'],pos.inputs[0])
    wet=mapped(g,pos.outputs['Z'],-695,994,(.05,.408,.84,0))
    rim=node(g,'MixRGB',-214,1076,'水痕');rim.blend_type='MULTIPLY'
    link(wet,rim.inputs[0]);link(mix.outputs[0],rim.inputs[1]);rim.inputs[2].default_value=srgb('858985')
    link(rim.outputs[0],bs.inputs[0])
    gloss=node(g,'MixRGB',-74,-670)
    link(wet,gloss.inputs[0]);link(bs.inputs['Roughness'].links[0].from_socket,gloss.inputs[1])
    gloss.inputs[2].default_value=(.31,.31,.31,1)
    link(gloss.outputs[0],bs.inputs['Roughness'])
