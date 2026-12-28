# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a standalone example in a clean Blender background process. Never render."""
from pathlib import Path
import sys, math
import bpy
from mathutils import Vector
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import studio, architecture, facade, lookdev

def track(cam,eye,target,lens,start,end):
    eye=Vector(eye);target=Vector(target)
    axis=(target-eye).normalized()
    side=axis.cross(Vector((0,0,1))).normalized()
    distance=(target-eye).length
    cam.data.dof.use_dof=True
    cam.data.dof.aperture_fstop=7.1
    for j in range(9):
        frame=round(start+(end-start)*j/8)
        t=(frame-start)/(end-start)
        q=t-.41*math.sin(t*math.tau)/math.tau-.5
        cam.location=eye+distance*q*(.055*axis+.046*side)
        studio.look(cam,target)
        cam.data.lens=lens*(1+.026*q)
        cam.data.dof.focus_distance=(cam.location-target).length
        for k in ('location','rotation_euler'):cam.keyframe_insert(k,frame=frame)
        for k in ('lens','dof.focus_distance'):cam.data.keyframe_insert(k,frame=frame)

def main(dst):
    if dst.suffix!='.blend' or dst.exists():raise ValueError('Choose a new .blend path')
    cfg=dict(eye=(8,-34,5.3),aim=(0,0,4.6),lens=40,sun=(-.88,-.65,.48),exposure=-.54)
    s=studio.prepare(cfg,64,3840)
    s.frame_start=1;s.frame_end=144
    p=studio.palette()
    architecture.Carpenters(p).hall(0,0,0,17.8,7.5,4.7,5,'hall','green',quality=2)
    facade.build()
    ground=studio.Batch(p)
    ground.box('stone',0,0,-.16,70,58,.32)
    ground.finish('庭院 · 样板地面')['study_group']='ground'
    lookdev.finishes()
    lookdev.sky(s,1,144)
    light=bpy.data.lights.new('檐下反光','AREA')
    light.energy=269;light.size=9;light.color=(1,.81,.61)
    studio.look(studio.link_obj(light,light.name,(0,-9,1.6)),(0,-3,4))
    s.camera['study_subject']='hall'
    track(s.camera,cfg['eye'],cfg['aim'],cfg['lens'],1,144)
    s.frame_set(72)
    s.render.filepath='//frames/';s.render.use_stamp_filename=False
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.34
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.022
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.overlay.show_overlays=False
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,copy=True)

if __name__=='__main__':main(Path(sys.argv[sys.argv.index('--')+1]).resolve())
