#!/bin/bash
# lf_finish.sh <dir> <out.mp4> <seed> : chunks -> piano bed -> -15 LUFS -> one two-pass encode under 95 MB (replaces longform_finish.sh + enc95.sh)
set -e; cd /home/claude/gnf; D=$1; OUT=$2; SEED=${3:-3}; mkdir -p out
ls $D/chunk_??.mp4 | sort | sed "s|^|file '$PWD/|;s|$|'|" > $D/chunks.txt
DUR=$(python3 -c "
import subprocess,glob
print(sum(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f])) for f in glob.glob('$D/chunk_??.mp4')))")
HITS=$(python3 -c "
import json; b=json.load(open('$D/beats.json')); print(','.join(str(x['t']) for i,x in enumerate(b) if i and x['sec']!=b[i-1]['sec']))")
python3 somber.py $D/music.wav $DUR "$HITS" $SEED
ffmpeg -y -loglevel error -i $D/voice.wav -i $D/music.wav -filter_complex "[0:a]aresample=48000,apad[v];[1:a]volume=-20dB[m];[v][m]amix=inputs=2:duration=shortest:normalize=0[a]" -map "[a]" -t $DUR $D/mix.wav
I=$(ffmpeg -i $D/mix.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -n 1 | awk '{print $2}'); G=$(python3 -c "print(round(-15.0 - ($I), 2))")
VB=$(python3 -c "print(min(4500000,int(92e6*8/$DUR - 160000)))"); T=$(mktemp -d)
ffmpeg -y -loglevel error -f concat -safe 0 -i $D/chunks.txt -c:v libx264 -preset veryfast -b:v $VB -pass 1 -passlogfile $T/p -an -f null /dev/null
ffmpeg -y -loglevel error -f concat -safe 0 -i $D/chunks.txt -i $D/mix.wav -map 0:v -map 1:a -c:v libx264 -preset veryfast -b:v $VB -pass 2 -passlogfile $T/p -pix_fmt yuv420p -af "volume=${G}dB,alimiter=limit=0.68:attack=2:release=80:level=false" -c:a aac -b:a 160k -ar 48000 -t $DUR -movflags +faststart out/$OUT
echo "FINISH OK out/$OUT $(stat -c%s out/$OUT) bytes, $VB bps, mix $I LUFS gain $G"
