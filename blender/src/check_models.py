# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Open each Cycles scene, check the camera and make its output portable."""
import bpy
from pathlib import Path
import json
path=Path(__file__).resolve().parents[1]
d=path/'scenes'
d.mkdir(exist_ok=True)
names=json.loads((path/'work/shots.json').read_text())
for i,s in enumerate(names):
    bpy.ops.wm.open_mainfile(filepath=str(path/f'work/final{i}.blend'),load_ui=False)
    scene=bpy.context.scene
    assert scene.render.engine=='CYCLES' and scene.camera and abs(scene.camera.data.lens-s['lens'])<1e-4
    assert scene.render.resolution_x==4320 and scene.render.resolution_y==2430
    if i==2:
        ob=next(o for o in scene.objects if o.type=='FONT')
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active=ob
        ob.select_set(True);bpy.ops.object.convert(target='MESH');ob.select_set(False)
    name=f"{i+1:02d} {s['name']}"
    if not i:name+='格局示意'
    scene.name=name
    scene.render.image_settings.media_type='IMAGE'
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_depth='8'
    scene.render.filepath='//renders/'+name+'.png'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(d/(name+'.blend')),compress=True,relative_remap=False)
    print('Checked',name,len(scene.objects),flush=True)
