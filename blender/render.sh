#!/bin/sh
# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
mkdir -p work
cp ../node_modules/three/build/three.module.js ../node_modules/three/build/three.core.js work/
cp ../barge.mjs work/
sed 's/}=make(id,W)/}=await make(id,W)/;s/70123456/01234567/;s/52000000/62500000/' ../render.mjs > work/render.mjs
node work/render.mjs "$@"
