# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
import sys,json,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sets import *
ids,W,spp,prefix=sys.argv[sys.argv.index('--')+1:]
W=int(W);spp=int(spp)
for c in ids:
    i=int(c);start=time.time()
    shot=SHOTS[i];s=prepare(shot,spp,W)
    build(i)
    path=WORK/(prefix+str(i))
    print('Stage',i,W,spp,len(D.objects),round(time.time()-start,2),flush=True)
    if prefix in ('final','test'):
        s.view_layers[0].use_pass_z=True
        s.view_layers[0].use_pass_object_index=True
        s.render.image_settings.media_type='MULTI_LAYER_IMAGE'
        s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
        s.render.image_settings.color_depth='32';s.render.image_settings.exr_codec='ZIP'
        s.render.filepath=str(path)+'.exr'
        s.cycles.use_auto_tile=True;s.cycles.tile_size=768
        bpy.ops.wm.save_as_mainfile(filepath=str(path)+'.blend',compress=True)
    else:s.render.filepath=str(path)+'.png'
    bpy.ops.render.render(write_still=True)
    if prefix in ('final','test'):
        s.render.image_settings.media_type='IMAGE'
        s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8';s.render.image_settings.compression=12
        D.images['Render Result'].save_render(str(path)+'.png',scene=s)
    (WORK/'shots.json').write_text(json.dumps(SHOTS,ensure_ascii=False))
    print('Completed',i,time.time()-start,flush=True)
