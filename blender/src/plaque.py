# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Local font outlines only. No historical autograph is assumed."""
from pathlib import Path
from fontTools import subset
font=next(Path('/System/Library/AssetsV2').glob('com_apple_MobileAsset_Font*/*/AssetData/Kaiti.ttc'),None)
index=4 if font else 2
if font is None:font=Path('/System/Library/Fonts/Supplemental/Songti.ttc')
subset.main([str(font),'--font-number='+str(index),'--text=圓明園正大光','--output-file=work/tablet.ttf'])
