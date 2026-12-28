# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Ray-traced landscape plates and depth / vegetation / pond passes."""
import json,sys,time,subprocess
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(base/'src'),str(base.parent/'blender/src')]
from sets import *
work=base/'work'
mode,ids=sys.argv[sys.argv.index('--')+1:]
preview=mode=='proof'
for key in ids.split(','):
    i=int(key)
    start=time.time()
    legacy={1:2,3:1,13:3,29:5,32:4,60:7}
    clock=i in [51,52,82,85]
    if clock:
        shot=SHOTS[6].copy()
        shot.update(sun=(-.67,-.71,.81),exposure=-.54)
        if i==51:shot.update(eye=(-1.26,-35.296,4.56),aim=(0,-6.03,4.972),lens=31)
        if i==52:shot.update(eye=(4.52,-17.283,2.081),aim=(-6.44,-8.51,2.259),lens=35)
        if i==82:shot.update(eye=(5.307,-12.484,2.424),aim=(5.297,-9.104,2.761),lens=53)
        if i==85:shot.update(eye=(5.07,-14.085,2.659),aim=(6.305,-10.347,2.667),lens=65)
    elif i>=80:
        from closeups import cameras
        base_id,eye,aim,lens=cameras[i]
        from designs import camera,landscape
        shot=SHOTS[legacy[base_id]].copy() if base_id in legacy else camera(base_id)
        shot.update(eye=eye,aim=aim,lens=lens)
    elif i in legacy:
        shot=SHOTS[legacy[i]].copy()
    else:
        from designs import camera,landscape
        shot=camera(i)
    w=1408 if preview else (4032 if i in (2,4,5,6,8,9,10,11,12) else 3968)
    hero = i>=80 or i in [1,3,29,60,23,4,10,39,67,44,5,61,51,52]
    samples=2 if preview else (6 if i>=80 or i in [51,52,1,3] else (4 if hero else 3))
    s=prepare(shot,samples,w);s.cycles.max_bounces=3 if hero else 2;s.cycles.glossy_bounces=1
    s.render.use_persistent_data=False
    if i in [82,85]:
        cam=s.camera
        cam.data.dof.use_dof=True
        cam.data.dof.focus_distance=(cam.location-V(shot['aim'])).length-.125
        cam.data.dof.aperture_fstop=1.66
        cam.data.dof.aperture_blades=9
        s.cycles.samples=4 if preview else 20
        s.cycles.glossy_bounces=2
    if i>=80 and not clock:
        if base_id in legacy:build(legacy[base_id])
        else:landscape(base_id)
    elif i in legacy:
        build(legacy[i])
    elif clock:
        import studio
        original_assets=studio.WORK
        studio.WORK=work
        build(6)
        studio.WORK=original_assets
        D.objects['jets'].hide_render=True
        D.objects['jets'].hide_viewport=True
        if i in [82,85]:
            lamp=D.lights.new('铜面轮廓光','AREA')
            lamp.energy=256;lamp.color=(1,.83,.62);lamp.size=1.1
            loc=V(shot['aim'])+V((1.65,1.1,2.1))
            look(link_obj(lamp,'反光板',loc),shot['aim'])
    else:landscape(i)
    for ob in D.objects:
        if ob.type=='MESH' and ('| 叶' in ob.data.name or '飘' in ob.name):ob.pass_index=3
        if ob.name.startswith('芦草'):ob.pass_index=6
    stem=work/str(i)
    print('Built',key,len(s.objects),round(time.time()-start,2),flush=True)
    if mode=='model':
        dest=base/'models'
        dest.mkdir(exist_ok=True)
        name=shot['name'] if i>=80 else next(k.split('\t')[2] for k in (base/'route.tsv').read_text().splitlines() if int(k.split('\t')[0])==i)
        s.render.resolution_x,s.render.resolution_y=3840,2160
        s.cycles.samples=40
        s.name=f'{i:02} {name}'
        s.render.filepath=f'//renders/{i:02} {name}.png'
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.clip_end=13000
                area.spaces.active.overlay.show_overlays=False
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(dest/f'{i:02} {name}.blend'),compress=True)
        continue
    if not preview:
        s.view_layers[0].use_pass_z=True
        s.view_layers[0].use_pass_object_index=True
        s.render.image_settings.media_type='MULTI_LAYER_IMAGE'
        s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
        s.render.image_settings.color_depth='32';s.render.image_settings.exr_codec='NONE'
        s.render.filepath=str(stem)+'.exr'
        s.cycles.use_auto_tile=True;s.cycles.tile_size=4096
    else:s.render.filepath=str(work/f'p{i}.png')
    bpy.ops.render.render(write_still=True)
    if not preview:
        s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG'
        s.render.image_settings.color_depth='8';s.render.image_settings.compression=5
        D.images['Render Result'].save_render(str(stem)+'.png',scene=s)
        with open(str(stem)+'.json','w') as fp:json.dump(shot,fp,ensure_ascii=False)
        subprocess.run([str(base.parent/'.venv/bin/python'),str(base/'src/extract.py'),str(stem)],check=True)
    print('Done',key,round(time.time()-start,1),flush=True)
