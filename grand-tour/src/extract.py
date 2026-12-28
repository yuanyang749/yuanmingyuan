# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
import sys,OpenEXR,numpy as np
from pathlib import Path
p=Path(sys.argv[1])
with OpenEXR.File(str(p)+'.exr',separate_channels=True) as exr:
    planes={k:v.pixels for part in exr.parts for k,v in part.channels.items()}
    d=next(v for k,v in planes.items() if 'Depth' in k)
    material=next(v for k,v in planes.items() if 'Object Index' in k)
    z=np.minimum(d,32000)
    with open(str(p)+'.canopy','wb') as mask:
        for layer in (3,4,5,6):np.packbits(material==layer).tofile(mask)
    np.where(material==1,-z,z).astype('<f2').tofile(str(p)+'.z')
p.with_suffix('.exr').unlink()
