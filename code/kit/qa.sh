f=$1; n=$(basename $f .mp4)
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)
I=$(ffmpeg -i $f -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -n2 | awk '{print $2}' | tr '\n' '/')
S=$(ffmpeg -i $f -af silencedetect=n=-45dB:d=1.5 -f null - 2>&1 | grep -c silence_end)
R=$(ffprobe -v error -select_streams v -show_entries stream=width,height,codec_name,pix_fmt -of csv=p=0 $f)
echo "$n dur=$D LUFS/peak=$I sil=$S size=$(stat -c%s $f) $R"
ffmpeg -y -loglevel error -i $f -vf "fps=${2:-12}/$D,scale=200:-1,tile=${2:-12}x1" -frames:v 1 /tmp/qa/$n.jpg
