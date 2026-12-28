#!/bin/sh
# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
mkdir -p models
../.venv/bin/python - <<'PY'
import shutil,json
from pathlib import Path
dest=Path('models')
route={q['id']:q['name'] for q in json.load(open('work/route.json'))}
for i,src in {0:1,1:3,3:2,13:4,29:6,32:5,60:8}.items():
    shutil.copyfile(next(Path('../blender/scenes').glob(f'{src:02} *.blend')),dest/f'{i:02} {route[i]}.blend')
PY
ids=$(../.venv/bin/python -c "print(','.join(str(n) for n in range(1,69) if n not in [1,3,13,29,32,60]))")
sh bake.sh model "$ids"
"/Applications/Blender.app/Contents/MacOS/Blender" -b -t 4 --factory-startup --python-exit-code 1 -P src/inspect_models.py
