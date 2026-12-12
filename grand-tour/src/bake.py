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
    if i in [51,52]:
        shot=SHOTS[6].copy()
        if i==52:shot.update(eye=(12.6,-23.1,2.1),aim=(1,-12,3.39),lens=40)
    else:
        from designs import camera,landscape
        shot=camera(i)
    w=736 if preview else (4032 if i in (2,4,5,6,8,9,10,11,12) else 3968)
    samples=2 if preview else (7 if i in [51,52] else 3)
    s=prepare(shot,samples,w);s.cycles.max_bounces=2;s.cycles.glossy_bounces=1
    s.render.use_persistent_data=False
    if i in [51,52]:
        import studio
        original_assets=studio.WORK
        studio.WORK=work
        build(6)
        studio.WORK=original_assets
        D.objects['jets'].hide_render=True
        D.objects['jets'].hide_viewport=True
    else:landscape(i)
    for ob in D.objects:
        if ob.type=='MESH' and ('| 叶' in ob.data.name or '飘' in ob.name):ob.pass_index=3
    stem=work/str(i)
    print('Built',key,len(s.objects),round(time.time()-start,2),flush=True)
    if mode=='model':
        dest=base/'models'
        dest.mkdir(exist_ok=True)
        name=next(k.split('\t')[2] for k in (base/'route.tsv').read_text().splitlines() if int(k.split('\t')[0])==i)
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
        s.render.image_settings.color_depth='8';s.render.image_settings.compression=9
        D.images['Render Result'].save_render(str(stem)+'.png',scene=s)
        with open(str(stem)+'.json','w') as fp:json.dump(shot,fp,ensure_ascii=False)
        subprocess.run([str(base.parent/'.venv/bin/python'),str(base/'src/extract.py'),str(stem)],check=True)
    print('Done',key,round(time.time()-start,1),flush=True)
