# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract upper-hemisphere radiance for the WebGL environment sampler."""
import OpenEXR
import numpy as np
from pathlib import Path
import subprocess

names = ['kloofendal_48d_partly_cloudy_puresky','kloppenheim_06_puresky','qwantani_sunset_puresky']
cache = Path('work')
cache.mkdir(exist_ok=True)
for j,name in enumerate(names):
    source = Path('../skies')/(name+'.exr')
    if not source.exists():
        source.parent.mkdir(exist_ok=True)
        url = f'https://dl.polyhaven.org/file/ph-assets/HDRIs/exr/4k/{name}_4k.exr'
        temporary = source.with_suffix('.part')
        subprocess.run(['curl','-fSL','--retry','2',url,'-o',str(temporary)],check=True)
        temporary.replace(source)
    with OpenEXR.File(str(source)) as file:
        frame = next(iter(file.channels().values())).pixels
        assert frame.shape[:2]==(2048,4096)
        radiance = np.ones((1024,4096,4),dtype='<f2')
        radiance[:,:,:3] = np.clip(frame[:1024,:,:3],0,65000)
        radiance.tofile(cache/f'sky{j}.f16')
