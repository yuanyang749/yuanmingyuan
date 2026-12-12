#!/bin/sh
# Build the seven-minute film locally on macOS. No publishing step.
set -eu
cd "$(dirname "$0")"

for cmd in python3.12 node npm ffmpeg ffprobe; do
  command -v "$cmd" >/dev/null || { echo "Missing command: $cmd" >&2; exit 1; }
done
for file in /Applications/Blender.app/Contents/MacOS/Blender \
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
            /System/Library/Fonts/Supplemental/Songti.ttc; do
  test -r "$file" || { echo "Missing file: $file" >&2; exit 1; }
done

npm ci --ignore-scripts --no-audit --no-fund
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

# The long tour reuses seven sets from the earlier Blender study.
(
  cd blender
  node src/prepare.mjs
  ../.venv/bin/python src/plaque.py
  ../.venv/bin/python src/landform.py
  sh bake.sh 0 1 2 3 4 5 7
)

cd grand-tour
../.venv/bin/python prep.py
node src/bronze.mjs
sets=$(../.venv/bin/python -c "print(','.join(str(i) for i in range(1,69) if i not in (1,3,13,29,32,60)))")
sh bake.sh final "$sets"
../.venv/bin/python score.py
shots=$(cut -f 1 route.tsv | paste -sd, -)
node render.mjs render "$shots"
sh assemble.sh
../.venv/bin/python src/guide.py
printf '4K film: %s/Yuanmingyuan-Grand-Tour-4K.mp4\n' "$PWD"
