cd /home/claude/gnf; s=$1; D=sh/$s
rm -f $D/chunk_*.mp4
DOC=$D python3 doc_short.py --chunk 0 1 > $D/render.log 2>&1 || { echo "RFAIL $s"; exit 1; }
bash longform_finish.sh $D gnf_doc_$s.mp4 $2 > $D/finish.log 2>&1 || { echo "FFAIL $s"; exit 1; }
bash enc720.sh out/gnf_doc_$s.mp4 out720/gnf_doc_$s.mp4 > $D/enc.log 2>&1 || { echo "EFAIL $s"; exit 1; }
echo "DONE $s $(tail -n1 $D/enc.log)"
