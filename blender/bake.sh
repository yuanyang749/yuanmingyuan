#!/bin/sh
set -eu
BL=/Applications/Blender.app/Contents/MacOS/Blender
for i in "$@"; do
  "$BL" -b -t 6 --factory-startup --python-exit-code 1 -P src/bake.py -- "$i" 4320 12 final
  ../.venv/bin/python src/pack.py "$i"
done
