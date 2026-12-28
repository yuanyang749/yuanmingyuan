# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Procedural materials shared by the first ten sets. Units are metres."""
import bpy

def srgb(hexcode):
    return tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)

def surface(key,tones,scale,rough,metal=0,coat=0,relief=.0004):
    mat=bpy.data.materials[key]
    graph=mat.node_tree
    graph.nodes.clear()
    def node(kind,x,y):
        n=graph.nodes.new('ShaderNode'+kind)
        n.location=x,y
        return n
    link=graph.links.new
    obj=node('TexCoord',-1330,120).outputs['Object']
    grain=node('VectorMath',-1100,120)
    grain.operation='MULTIPLY'
    link(obj,grain.inputs[0])
    grain.inputs[1].default_value=scale
    def noise(source,freq,detail,distort,y):
        n=node('TexNoise',-860,y)
        link(source,n.inputs['Vector'])
        n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.6
        n.inputs['Distortion'].default_value=distort
        return n.outputs['Fac']
    fibres=noise(grain.outputs[0],1,4,.35,400)
    pores=noise(obj,294,2.5,.12,-40)
    patches=noise(obj,3.9,3.2,.22,-450)
    def blend(fac,a,b,x,y):
        mix=node('MixRGB',x,y)
        mix.inputs[0].default_value=fac
        link(a,mix.inputs[1])
        link(b,mix.inputs[2])
        return mix.outputs[0]
    color=blend(.18,fibres,patches,-600,460)
    ramp=node('ValToRGB',-350,490)
    link(color,ramp.inputs[0])
    r=ramp.color_ramp
    r.elements[0].position=.31
    r.elements[0].color=srgb(tones[0])
    r.elements[1].position=.69
    r.elements[1].color=srgb(tones[2])
    r.elements.new(.49).color=srgb(tones[1])
    m=node('MapRange',-300,110)
    link(blend(.45,pores,patches,-600,95),m.inputs['Value'])
    for i,v in enumerate((.35,.65,*rough),1):m.inputs[i].default_value=v
    bump=node('Bump',-300,-235)
    bump.inputs['Distance'].default_value=relief
    bump.inputs['Strength'].default_value=.54
    link(blend(.29 if not metal else .49,fibres,pores,-600,-235),bump.inputs['Height'])
    shader=node('BsdfPrincipled',80,415)
    link(ramp.outputs[0],shader.inputs['Base Color'])
    link(m.outputs[0],shader.inputs['Roughness'])
    link(bump.outputs['Normal'],shader.inputs['Normal'])
    shader.inputs['Metallic'].default_value=metal
    if coat:
        shader.inputs['Coat Weight'].default_value=coat
        shader.inputs['Coat Roughness'].default_value=.235
        link(bump.outputs['Normal'],shader.inputs['Coat Normal'])
    link(shader.outputs[0],node('OutputMaterial',445,415).inputs[0])
    mat.diffuse_color=srgb(tones[1])
