#!/bin/sh
# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
# Use the final mixes, including music and ambience, without calling a speech API.
set -eu
cd "$(dirname "$0")"
audio=Yuanmingyuan-Narration.m4a
digest=033d3280d2dc26f8bd2ba974c7c83014d1ebea569161ec50107ca38299b91ed6
if [ ! -f "work/$audio" ]; then
  curl -fL --retry 3 "https://github.com/yuanyang749/yuanmingyuan/releases/download/tour-v2/$audio" -o "work/$audio.part"
  echo "$digest  work/$audio.part" | shasum -a 256 -c -
  mv "work/$audio.part" "work/$audio"
else
  echo "$digest  work/$audio" | shasum -a 256 -c -
fi

ff=$(../.venv/bin/python -c 'import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())')
"$ff" -v error -y -nostdin -hwaccel videotoolbox -i work/Music-4K.mp4 -i "work/$audio" \
  -map 0:v:0 -map 1:a:0 -map 1:a:1 -map_metadata 0 -map_chapters 0 \
  -vf 'ass=narration/Guide.zh-en.ass' -c:v h264_videotoolbox -profile:v high -level:v 5.1 \
  -coder cabac -pix_fmt yuv420p -g 48 -colorspace bt709 -color_trc iec61966-2-1 -color_primaries bt709 -color_range tv \
  -b:v 39000k -maxrate 55000k -bufsize 78000k -video_track_timescale 24000 \
  -metadata title="圆明三园 · 画中行 | 中英双语解说 · Algenib" \
  -c:a copy -disposition:a:0 default -disposition:a:1 0 -movflags +faststart work/Narrated-4K.mp4
mv work/Narrated-4K.mp4 Yuanmingyuan-Grand-Tour-4K.mp4
