# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Native editable, root-anchored deformation. Use matching wave functions for stems and flowers."""
from math import sin,cos,tau
import bpy
import numpy as np

def coords(mesh):
    co=np.empty(3*len(mesh.vertices),dtype=np.float32)
    mesh.vertices.foreach_get('co',co)
    return co.reshape(-1,3)

def breeze(f):
    t=f/24
    return (.71*sin(2.21*t)+.215*sin(3.42*t+.67),.67*cos(2.21*t)+.27*sin(3.03*t+.7))

def deform(o,displacements,times,curve=breeze):
    pos=coords(o.data)
    o.shape_key_add(name='静止',from_mix=False)
    for j,(label,delta) in enumerate(displacements):
        key=o.shape_key_add(name=label,from_mix=False)
        key.slider_min=-1;key.slider_max=1
        key.data.foreach_set('co',np.ascontiguousarray(pos+delta,dtype='f').ravel())
        for f in times:
            key.value=curve(f)[j]
            key.keyframe_insert('value',frame=f)

def tree(o,xyz,times):
    x,y,z=xyz.T;name=o.data.name
    phi=.73*x+.5*y-.22*z
    H=np.maximum(0,z-.34)/9
    bend=H**1.61*(.054+.028*np.cos(phi))
    # Secondary leaf motion adds tip flutter but keeps twig and canopy in phase.
    flutter=.011*H*np.sin(2.81*x+y*.93+1.1*z) if '叶' in name or '杏' in name else 0
    if name.startswith('willow') and '叶' in name:
        flutter+=.063*np.clip((7.91-z)/3,0,1)*np.sin(x+y)
    if name.startswith('pine'):bend*=.68
    u=bend+flutter
    a=np.column_stack((u,.34*u,.16*u*np.sin(phi)))
    b=np.column_stack((u*np.sin(phi)*.64,u*.29,u*np.cos(phi)*.24))
    deform(o,[('树冠 · 主风',a),('枝梢 · 回摆',b)],times)

def flower_offsets(x,y,z,lotus):
    amp=np.maximum(0,z+.047 if lotus else z-1.54)**1.55*(.042 if lotus else .032)
    p=.43*x-.26*y
    d=np.stack((amp,amp*.3,amp*.043),axis=-1)
    return d*np.cos(p)[...,None],d*np.sin(p)[...,None]

def flowers(o,lotus,times):
    a,b=flower_offsets(*o.location,lotus)
    for f in times:
        p,q=breeze(f)
        o.delta_location=a*p+b*q
        o.keyframe_insert('delta_location',frame=f)
        if o.name.startswith('莲叶'):
            o.delta_rotation_euler.x=.025*sin(f*.151+o.location.x*.68)
            o.keyframe_insert('delta_rotation_euler',index=0,frame=f)
