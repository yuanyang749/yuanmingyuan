#!/bin/sh
set -eu
BL=/Applications/Blender.app/Contents/MacOS/Blender
for i in "$@"; do
  "$BL" -b -t 6 --factory-startup --python-exit-code 1 -P src/bake.py -- "$i" 1024 4 proof
done
