#!/bin/sh
set -e
"/Applications/Blender.app/Contents/MacOS/Blender" -b -t 6 --factory-startup --python-exit-code 1 -P src/bake.py -- "$1" "$2"
