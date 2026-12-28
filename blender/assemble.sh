#!/bin/sh
# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
mkdir -p work
: > work/sequence.txt
printf ';FFMETADATA1\ntitle=圆明园 · 三园水色\ncomment=清代园景三维艺术推演，片头地图参照 Kallgan《Yuanmingyuan plan》简化重绘及立体化，地图改编部分采用 CC BY-SA 3.0。https://commons.wikimedia.org/wiki/File:Yuanmingyuan_plan.jpg  https://creativecommons.org/licenses/by-sa/3.0/\n' >work/chapters.txt
append_shot() {
  printf "file '%s.mp4'\n" "$1" >>work/sequence.txt
  printf '[CHAPTER]\nTIMEBASE=1/1000\nSTART=%s000\nEND=%s000\ntitle=%s\n' "$2" "$3" "$4" >>work/chapters.txt
}
append_shot 0 0 7 三园格局示意
append_shot 1 7 14 九洲清晏
append_shot 2 14 20 正大光明
append_shot 3 20 26 万方安和
append_shot 4 26 32 蓬岛瑶台
append_shot 5 32 39 方壶胜境
append_shot 6 39 46 海晏堂
append_shot 7 46 55 涵秋馆
ffmpeg -hide_banner -loglevel warning -y -f concat -safe 0 -i work/sequence.txt -i ../score.wav -f ffmetadata -i work/chapters.txt \
  -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 -c:v copy -video_track_timescale 24000 \
  -c:a aac -b:a 320k -ar 48000 -af 'loudnorm=I=-14.5:LRA=9:TP=-1.7' -movflags +faststart Yuanmingyuan-Blender-4K.mp4
