import json, sys, os, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, CX, FPS = 1080, 1920, 525, 30
F = "fonts/fontsource-cormorant-garamond-5.3.0/package/files/cormorant-garamond-latin-"
M = "fonts/fontsource-montserrat-5.3.0/package/files/montserrat-latin-"
fnt = lambda p, s: ImageFont.truetype(p, s)
SER, SERB, SB, BL = F + "700-italic.woff", F + "700-normal.woff", M + "700-normal.woff", M + "900-normal.woff"
YEL, WHITE = (250, 232, 70), (255, 255, 255)
spec = next(v for v in json.load(open("verse_specs.json")) if v["id"] == sys.argv[1]); ID = spec["id"]
def wrap(d, t, f, w):
    L, cur = [], ""
    for x in t.split():
        n = (cur + " " + x).strip()
        if cur and d.textlength(n, font=f) > w: L.append(cur); cur = x
        else: cur = n
    return L + [cur]
def put(d, t, path, size, y, w=880, fill=WHITE, gap=1.2, sw=4, maxl=9, draw=True):
    f = fnt(path, size)
    while len(wrap(d, t, f, w)) > maxl and size > 40: size -= 4; f = fnt(path, size)
    for l in wrap(d, t, f, w):
        if draw: d.text((CX - d.textlength(l, font=f) / 2, y), l, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=(20, 12, 8, 235))
        y += int(size * gap)
    return y
def slide(s):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    def body(draw, y):
        if s.get("label"): y = put(d, s["label"], SB, 40, y, 900, YEL, draw=draw) + 46
        y = put(d, s["ref"].upper(), BL, 74 if len(s["ref"]) < 15 else 62, y, 980, YEL, sw=6, draw=draw) + 34
        y = put(d, s["text"], SER, 86 if len(s["text"]) < 130 else 74, y, 860, WHITE, 1.16, draw=draw) + 44
        if s.get("note"): y = put(d, s["note"], SB, 46, y, 800, WHITE, draw=draw)
        return y
    h = body(False, 0); body(True, int(900 - h / 2))
    put(d, "@GODNOFILTER", SB, 30, 205, sw=3)
    a = lay.split()[3]
    sh = a.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(60)).point(lambda v: int(min(255, v * 1.1) * 0.66))
    b = Image.new("RGBA", (W, H), (24, 14, 10, 0)); b.putalpha(sh)
    return Image.alpha_composite(b, lay)
D = f"hope/{ID}"; os.makedirs(D, exist_ok=True)
for i, s in enumerate(spec["slides"]): slide(s).save(f"{D}/o{i}.png")
voiced = spec.get("voiced", True); segs, wav, sr = [], [], 24000
if voiced:
    from kokoro_onnx import Kokoro
    k = Kokoro("models/kokoro-v1.0.onnx", "models/voices-v1.0.bin")
t = 0.0
for i, s in enumerate(spec["slides"]):
    t0 = t
    if voiced:
        wav.append(np.zeros(int(sr * 0.25), np.float32)); t += 0.25
        for j, line in enumerate(s["say"]):
            x, _ = k.create(line, voice="am_michael", speed=0.92, lang="en-us"); x = x.astype(np.float32)
            nz = np.where(np.abs(x) > 0.01)[0]; x = x[max(0, nz[0] - 700): nz[-1] + 2000]
            g = np.zeros(int(sr * 0.45), np.float32); wav += [x, g]; t += (len(x) + len(g)) / sr
        ex = 1.6
    else: ex = spec["secs"]
    wav.append(np.zeros(int(sr * ex), np.float32)); t += ex; segs.append((t0, t))
TOT = t
src = f"vid/{spec['vid']}.src.mp4"; sl = spec.get("slow", 1.0); sd = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
need = TOT / sl; print(ID, f"TOT {TOT:.1f} need {need:.1f} src {sd:.1f}")
assert need <= sd - spec.get("ss", 0) + 0.05, ("footage short", need, sd)
bgf = f"setpts={sl}*PTS,{'framerate' if sl != 1.0 else 'fps'}={'fps=' if sl != 1.0 else ''}{FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=brightness={spec.get('br', 0.0)}:saturation=1.08:gamma={spec.get('gm', 1.05)}"
if "--still" in sys.argv:
    for n, tt in enumerate((0.1, need - 0.15)):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(spec.get("ss", 0) + tt), "-i", src, "-i", f"{D}/o0.png", "-filter_complex", f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=brightness={spec.get('br', 0.0)}:saturation=1.08:gamma={spec.get('gm', 1.05)}[b];[b][1:v]overlay=0:0", "-frames:v", "1", f"{D}/s{n}.jpg"], check=True)
    sys.exit()
subprocess.run(["python3", "hope_music.py", f"{D}/m.wav", f"{TOT + 0.5:.2f}", str(spec.get("seed", 1))], check=True, capture_output=True)
inp = ["-ss", str(spec.get("ss", 0)), "-i", src, "-loop", "1", "-t", f"{TOT:.2f}", "-i", f"{D}/o0.png"]
fc = [f"[0:v]{bgf}[b]", "[b][1:v]overlay=0:0[v0]"]
if voiced:
    sf.write(f"{D}/v.wav", np.concatenate(wav), sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/v.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", "48000", f"{D}/v48.wav"], check=True)
    inp += ["-i", f"{D}/v48.wav", "-i", f"{D}/m.wav"]; fc.append("[3:a]volume=-17dB[m];[2:a]apad[v];[v][m]amix=inputs=2:duration=shortest:normalize=0,volume=0.6dB,alimiter=limit=0.89:level=false[a]")
else: inp += ["-i", f"{D}/m.wav"]; fc.append("[2:a]anull[a]")
out = f"out/{ID}.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", ";".join(fc), "-map", "[v0]", "-map", "[a]", "-t", f"{TOT:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", out], check=True)
subprocess.run(["bash", "enc720.sh", out, f"out720/{ID}.mp4"], check=True)
