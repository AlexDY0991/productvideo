#!/usr/bin/env bash
# ./encode.sh <frames_dir> <score.wav> <out.mp4> [crf]
set -e
G=$(ffmpeg -hide_banner -nostats -i "$2" -af loudnorm=I=-14:TP=-1.2:print_format=json -f null - 2>&1 | python3 -c "import sys,json,re;d=json.loads(re.search(r'\{[^{}]*\}',sys.stdin.read()).group(0));print(min(-14-float(d['input_i']),-1.2-float(d['input_tp'])))")
ffmpeg -v error -y -framerate 24 -i "$1/f_%04d.jpg" -i "$2" -filter:a "volume=${G}dB" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf "${4:-16}" -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -ar 48000 -t 28 -movflags +faststart "$3"
