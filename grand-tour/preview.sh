#!/bin/sh
# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
film=Yuanmingyuan-Grand-Tour-4K.mp4
ffmpeg -v error -y -threads 3 -ss 179 -t 6 -i "$film" -threads 3 -ss 307 -t 16 -i "$film" -threads 3 -ss 403 -t 8 -i "$film" \
 -filter_complex "[0:v]setpts=PTS-STARTPTS,scale=1920:1080:flags=lanczos[a];[1:v]setpts=PTS-STARTPTS,scale=1920:1080:flags=lanczos[b];[2:v]setpts=PTS-STARTPTS,scale=1920:1080:flags=lanczos[c];[0:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.32,afade=t=out:st=5.69:d=0.31[d];[1:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.26,afade=t=out:st=15.69:d=0.31[e];[2:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.26,afade=t=out:st=7:d=1[f];[a][b][c]concat=n=3:v=1:a=0,fade=t=out:st=29.3:d=0.7[v];[d][e][f]concat=n=3:v=0:a=1[s]" \
 -map '[v]' -map '[s]' -map_metadata -1 -map_chapters -1 -c:v h264_videotoolbox -b:v 7800k -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -metadata title='圆明三园 · 秋色与水法 | 三十秒选段' Preview-30s.mp4
ffprobe -v error -show_entries stream=width,height,duration,nb_frames -of compact Preview-30s.mp4
