#!/usr/bin/env bash
# Frames (f_00000.png …, 30 fps) + WAV → delivery MP4: H.264 High, yuv420p, BT.709 tagged, AAC 256 kbps, faststart.
# usage: tools/encode.sh <frames_dir> <audio.wav> <out.mp4>
set -euo pipefail
frames="$1"; audio="$2"; out="$3"
ext=$(ls "$frames" | grep -m1 -oE '\.(png|jpg)$')
ffmpeg -v error -y -framerate 30 -i "$frames/f_%05d$ext" -i "$audio" \
  -map 0:v -map 1:a \
  -vf "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p" \
  -c:v libx264 -preset slow -crf 17 -maxrate 22M -bufsize 44M -profile:v high -tune film \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$out"
ffprobe -v error -show_entries format=duration,bit_rate:stream=codec_name,width,height,r_frame_rate,nb_frames -of compact "$out"
