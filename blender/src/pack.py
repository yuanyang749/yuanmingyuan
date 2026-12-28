# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Read Cycles metric Z and Object Index passes for the GPU camera and lake."""
import numpy as np
import sys,OpenEXR
from pathlib import Path
path=Path('work')/('final'+sys.argv[1])
with OpenEXR.File(str(path)+'.exr',separate_channels=True) as f:
    channels={key: value for part in f.parts for key,value in part.channels.items()}
    print(list(channels))
    def read(name):
        return next(channel.pixels for key,channel in channels.items() if name in key)
    d=read('Depth');idx=read('Object Index')
    print(d.shape,float(np.min(d)),float(np.max(d)),np.unique(idx,return_counts=True))
    # Half-float metric depth, negative for pixels whose closest surface is liquid.
    v=np.clip(d,0,32000)
    if sys.argv[1]=='6':np.packbits(idx==2).tofile(str(path)+'.jets')
    np.where(idx==1,-v,v).astype('<f2').tofile(str(path)+'.z')
