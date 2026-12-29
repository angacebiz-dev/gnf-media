#!/bin/bash
# Rebuild /home/claude/gnf from the gnf-media clone at /home/claude/gnf-media (only if the workspace was wiped). ~2 min.
set -e
R=/home/claude/gnf-media; mkdir -p /home/claude/gnf/{models,fonts,out,vid,im,jl,share/out}; cd /home/claude/gnf
cp -rn $R/code/doclf/. $R/code/share/. $R/code/kit/. . ; cp -rn $R/code/cartoon/*.py $R/code/cartoon/assets/heads $R/code/cartoon/assets/body_*.png jl/; cp -n $R/code/cartoon/assets/im/*.jpg im/
pip install --break-system-packages -q kokoro-onnx soundfile numpy pillow scipy
U=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s models/$f ] || curl -sSL -o models/$f $U/$f; done
cd fonts; for p in montserrat cormorant-garamond; do npm pack -s @fontsource/$p@5.3.0; mkdir -p fontsource-$p-5.3.0; tar xzf fontsource-$p-5.3.0.tgz -C fontsource-$p-5.3.0; done
cp -n $R/code/share/clips/*.mp4 /home/claude/gnf/vid/; echo SETUP OK
