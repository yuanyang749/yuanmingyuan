#!/bin/sh
# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
mkdir -p work
# Match the shot lengths and the score, in seconds.
: > work/sequence.txt
printf ';FFMETADATA1\ntitle=圆明园 · 水云间\ncomment=清代园景三维艺术复原，片头示意图参照 Kallgan《Yuanmingyuan plan》简化重绘及立体化，地图部分采用 CC BY-SA 3.0。https://commons.wikimedia.org/wiki/File:Yuanmingyuan_plan.jpg  https://creativecommons.org/licenses/by-sa/3.0/\n' >work/chapters.txt
append_shot() {
  printf "file '%s.mp4'\n" "$1" >>work/sequence.txt
  printf '[CHAPTER]\nTIMEBASE=1/1000\nSTART=%s000\nEND=%s000\ntitle=%s\n' "$2" "$3" "$4" >>work/chapters.txt
}
append_shot 7 0 7 三园格局
append_shot 0 7 14 后湖九洲
append_shot 1 14 20 正大光明
append_shot 2 20 26 九洲清晏
append_shot 3 26 32 万方安和
append_shot 4 32 39 蓬岛瑶台
append_shot 5 39 46 海晏堂
append_shot 6 46 55 福海夕照
ffmpeg -hide_banner -loglevel warning -y -f concat -safe 0 -i work/sequence.txt -i score.wav -f ffmetadata -i work/chapters.txt \
  -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 -c:v copy -video_track_timescale 24000 \
  -c:a aac -b:a 256k -ar 48000 -af volume=1.5dB -movflags +faststart Yuanmingyuan-4K.mp4
