# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import bpy,json
root=Path(__file__).resolve().parents[1]
sets=sorted((root/'models').glob('*.blend'))
assert len(sets)==69
for i,path in enumerate(sets):
    assert int(path.name[:2])==i
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    scene=bpy.context.scene
    cam=json.loads((root/f'work/{i}.json').read_text())
    assert scene.render.engine=='CYCLES' and scene.camera and abs(scene.camera.data.lens-cam['lens'])<1.e-4
    assert max(abs(a-b) for a,b in zip(scene.camera.location,cam['eye']))<.001
    assert len(scene.objects)>3 and scene.render.resolution_x>=3840
    missing=[p for p in bpy.utils.blend_paths(absolute=True) if p and not Path(p).exists()]
    assert not missing,missing
    print('Checked',path.stem,len(scene.objects),flush=True)
