#!/bin/sh
# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
../.venv/bin/python - <<'PY'
import json,subprocess,wave
route=json.load(open('work/route.json'))
for q in route:
    movie=f"work/{q['id']}.mp4"
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',movie]))['streams'][0]
    assert (info['width'],info['height'],info['avg_frame_rate'],int(info['nb_frames']),float(info['duration']))==(3840,2160,'24/1',q['duration']*24,q['duration']),movie
with wave.open('work/score.wav') as music:
    assert (music.getframerate(),music.getnchannels(),music.getnframes())==(48000,2,420*48000)
print('Verified all 71 shots and the complete stereo soundtrack.')
PY
ffmpeg -hide_banner -loglevel warning -y -f concat -safe 0 -i work/sequence.txt -i work/score.wav -f ffmetadata -i work/chapters.txt \
  -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 -c:v copy -video_track_timescale 24000 \
  -c:a aac -b:a 320k -ar 48000 -af 'loudnorm=I=-14.5:LRA=9:TP=-1.7' -movflags +faststart work/Music-4K.mp4
../.venv/bin/python - <<'PY'
import json,subprocess
route=json.load(open('work/route.json'))
film=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json','work/Music-4K.mp4']))
assert len(film['chapters'])==len(route)
for c,q in zip(film['chapters'],route):
    assert float(c['start_time'])==q['start'] and float(c['end_time'])==q['start']+q['duration'],(c,q)
print('Chapter starts and ends OK.')
for s in film['streams']:
    print(s['codec_name'],s['duration'],s.get('nb_frames'))
PY
