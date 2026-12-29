#!/bin/bash
# lf.sh <dir> : render every missing chunk (12), 2 at a time, safe to re-run
cd /home/claude/gnf; export DOC=$1
for c in $(seq 0 11); do n=$(printf %02d $c); [ -f $DOC/chunk_$n.mp4 ] || echo $c; done | xargs -P 2 -I[] sh -c 'python3 doc_story.py --chunk [] 12 > $DOC/chunk[].log 2>&1'
ls $DOC/chunk_*.mp4 | wc -l
