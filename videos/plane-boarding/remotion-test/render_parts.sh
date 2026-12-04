#!/bin/bash
# Render Full in 300-frame parts (fresh browser each, memory capped), then join and add the voice.
set -eo pipefail
cd "$(dirname "$0")"
mkdir -p out/parts
for a in $(seq 0 300 1800); do
  b=$((a + 299)); [ $b -gt 2099 ] && b=2099
  p=out/parts/p$(printf %04d $a).mp4
  [ -s "$p" ] && continue
  systemd-run --user --scope -p MemoryMax=7G -q npx remotion render src/index.ts Full "$p" --frames=$a-$b --concurrency=${CONC:-1} --muted --log=error 2>&1 | grep -v Warning | tail -3
  echo "part $a-$b done"
done
ls out/parts/p*.mp4 | sed "s/^/file '/; s/$/'/; s/out\/parts\///" > out/parts/list.txt
FF=$(cd ../../.. && ~/.local/share/uv/tools/manimgx/bin/python -c "from kit import ffmpeg; print(ffmpeg())")
"$FF" -v error -y -f concat -safe 0 -i out/parts/list.txt -i public/voice.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 224k -shortest out/full.mp4
ls -la out/full.mp4
