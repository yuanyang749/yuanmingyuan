#!/bin/sh
# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
set -e
"/Applications/Blender.app/Contents/MacOS/Blender" -b -t 6 --factory-startup --python-exit-code 1 -P src/bake.py -- "$1" "$2"
