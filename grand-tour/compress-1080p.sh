#!/bin/sh
# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
ffmpeg -v error -y -hwaccel videotoolbox -i Yuanmingyuan-Grand-Tour-4K.mp4 -map 0:v:0 -map 0:a -map_metadata 0 -map_chapters 0 -vf 'scale=1920:1080:flags=lanczos+accurate_rnd,setsar=1' -c:v h264_videotoolbox -profile:v high -level:v 4.1 -coder cabac -pix_fmt yuv420p -b:v 6600k -maxrate 10000k -bufsize 16000k -g 48 -colorspace bt709 -color_trc iec61966-2-1 -color_primaries bt709 -color_range tv -c:a copy -video_track_timescale 24000 -movflags +faststart Yuanmingyuan-Grand-Tour-1080p.mp4
