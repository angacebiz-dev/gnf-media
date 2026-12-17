# Everyone in the Christmas Story, Explained (12:30)
Rebuilt Thu Dec 17, 2026 from pipeline/lf_christmasexplained_build.md (project doc). Two image changes from that recipe:
- remnight (Rembrandt night piece): levels stretch from percentile 12 to 99.7, gamma 0.62, warm tint (the old gamma + gain came out flat grey).
- botticini (round Magi painting): crop 0.16,0.17,0.84,0.83 so the grey museum background doesn't show.
Setup from scratch: mkdir gnf/{models,bsb,out}; copy code/doclf/*; npm pack @fontsource/montserrat@5.3.0 + @fontsource/cormorant-garamond@5.3.0 into fonts/<tgz name>/; pip install kokoro-onnx soundfile; Kokoro files from github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0).
