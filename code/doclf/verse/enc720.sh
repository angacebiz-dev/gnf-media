#!/bin/bash
set -e; IN=$(realpath $1); OUT=$(realpath -m $2); T=$(mktemp -d)
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $IN)
VB=$(python3 -c "print(min(4000000,int(2.75e6*8/$DUR - 72000)))")
cd $T
ffmpeg -y -loglevel error -i $IN -vf "scale=720:1280:flags=lanczos,hqdn3d=1.5:1.5:4:4" -c:v libx264 -preset slow -b:v $VB -pass 1 -an -f mp4 /dev/null
ffmpeg -y -loglevel error -i $IN -vf "scale=720:1280:flags=lanczos,hqdn3d=1.5:1.5:4:4" -c:v libx264 -preset slow -b:v $VB -pass 2 -pix_fmt yuv420p -c:a aac -b:a 64k -ar 44100 -movflags +faststart $OUT
echo "$OUT $(stat -c%s $OUT) bytes, video ${VB} bps"; rm -rf $T
