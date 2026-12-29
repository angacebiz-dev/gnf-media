"""God No Filter SHARE verse video (Lodo, Dec 28 2026): spoken verse over real driving footage, "God knew you needed this verse today", send-it line.
python3 share_video.py <id> [--still]   specs in share_specs.json (id, vid, ss, ref, text, open, hope[], send, close, flip, gm, seed)"""
import json, sys, os, subprocess, re, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import bsb
W, H, FPS = 1080, 1920, 30
M = "fonts/fontsource-montserrat-5.3.0/package/files/montserrat-latin-"
BL, SB = M + "900-normal.woff", M + "700-normal.woff"
YEL, WHITE = (255, 226, 74), (255, 255, 255)
S = next(v for v in json.load(open("share_specs.json")) if v["id"] == sys.argv[1]); ID = S["id"]
ok, p, full = bsb.check(S["text"], S["ref"]); assert ok, ("BSB FAIL", p, full)
D = f"share/{ID}"; os.makedirs(D, exist_ok=True)
book, cv = S["ref"].rsplit(" ", 1); ch, vs = cv.split(":")
sayref = f"{book.replace('1 ', 'First ').replace('2 ', 'Second ')} {ch}, " + (f"verses {vs.replace('-', ' and ' if int(vs.split('-')[1]) - int(vs.split('-')[0]) == 1 else ' through ')}" if "-" in vs else f"verse {vs}") + "."
sayref = sayref.replace("Psalm ", "Psalm ")
clean = lambda t: t.replace("...", "").replace("LORD", "Lord").strip()
lines = [(S["open"], WHITE), (S.get("read", "Read it with me. And when it's done, send it to someone you love."), WHITE), (sayref, YEL)]
lines += [(x, YEL) for x in re.split(r"(?<=[.;:!?])\s+", S["text"].replace("...", "").strip())]
lines += [(x, WHITE) for x in S["hope"]] + [(S["send"], WHITE), (S["close"], WHITE)]
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx", "models/voices-v1.0.bin")
sr, t, wav, caps = 24000, 0.12, [np.zeros(int(24000 * .12), np.float32)], []
def chunks(s):
    out, cur = [], []
    ws = s.split()
    for i, w in enumerate(ws):
        cur.append(w); n = len(" ".join(cur))
        if len(cur) >= 4 or n >= 17 or w[-1] in ".,;:!?": out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    i = 1
    while i < len(out):
        if len(out[i]) <= 6 and out[i-1][-1] not in ".;:!?" : out[i-1] += " " + out.pop(i)
        else: i += 1
    return out
for n, (s, col) in enumerate(lines):
    x, _ = k.create(clean(s), voice="am_michael", speed=S.get("speed", 0.95), lang="en-us"); x = x.astype(np.float32)
    nz = np.where(np.abs(x) > .01)[0]; x = x[max(0, nz[0] - 500): nz[-1] + 1500]; d = len(x) / sr
    cs = chunks(s if n != 2 else S["ref"]); wt = [len(c) + 3 + (4 if c[-1] in ".,;:!?" else 0) for c in cs]; a = t
    for c, w in zip(cs, wt): b = a + d * w / sum(wt); caps.append([a, b, c, col]); a = b
    g = .55 if n in (1, 2) else .34
    caps[-1][1] += g; wav += [x, np.zeros(int(sr * g), np.float32)]; t += d + g
tail = 1.1; wav.append(np.zeros(int(sr * tail), np.float32)); TOT = t + tail; caps[-1][1] = TOT; caps[0][0] = 0
# first card = whole hook on frame 1
hook_end = [c for c in caps][len(chunks(S["open"])) - 1][1]; caps = [[0, hook_end, S["open"], WHITE]] + caps[len(chunks(S["open"])):]
fnt = lambda p, s: ImageFont.truetype(p, s)
def card(txt, col):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    f = fnt(BL, 66); r = S["ref"].upper(); w = d.textlength(r, font=f); y = 300
    d.rounded_rectangle((W/2 - w/2 - 38, y - 14, W/2 + w/2 + 38, y + 92), 26, fill=(12, 12, 16, 190)); d.text((W/2, y + 38), r, font=f, fill=YEL + (255,), anchor="mm")
    size = 104
    def wrap(f):
        L, cur = [], ""
        for x in txt.split():
            n = (cur + " " + x).strip()
            if cur and d.textlength(n, font=f) > 900: L.append(cur); cur = x
            else: cur = n
        return L + [cur]
    while True:
        f = fnt(BL, size); L = wrap(f)
        if (len(L) <= 4 and max(d.textlength(l, font=f) for l in L) <= 920) or size < 60: break
        size -= 6
    lh = int(size * 1.16); y = 900 - lh * len(L) / 2
    sh = Image.new("L", (W, H)); ds = ImageDraw.Draw(sh)
    for i, l in enumerate(L): ds.text((W/2, y + i*lh + lh/2), l, font=f, fill=255, anchor="mm", stroke_width=16)
    sh = sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .62)); b = Image.new("RGBA", (W, H), (0, 0, 0, 0)); b.putalpha(sh); im = Image.alpha_composite(b, im); d = ImageDraw.Draw(im)
    for i, l in enumerate(L): d.text((W/2, y + i*lh + lh/2), l, font=f, fill=col + (255,), anchor="mm", stroke_width=7, stroke_fill=(10, 10, 14, 255))
    d.text((W/2, 1420), "@godnofilter", font=fnt(SB, 34), fill=(255, 255, 255, 215), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, 170))
    return im
src = f"vid/{S['vid']}.src.mp4"; ss = S.get("ss", 0); sd = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
sl = max(1.0, TOT / (sd - ss - .1)); print(ID, f"TOT {TOT:.1f} src {sd:.1f} slow {sl:.2f}")
assert sl <= 1.6, "footage short"
fl = "hflip," if S.get("flip") else ""
vf = f"setpts={sl:.4f}*PTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,crop={W}:{H}:(iw-ow)*{S.get('cx', .5)}:(ih-oh)/2,{fl}eq=brightness={S.get('br', 0)}:saturation={S.get('sat', 1.08)}:gamma={S.get('gm', 1.0)},setsar=1"
if "--still" in sys.argv:
    for i in (0, len(caps) // 3):
        card(caps[i][2], caps[i][3]).save(f"{D}/st.png"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ss + caps[i][0]), "-i", src, "-i", f"{D}/st.png", "-filter_complex", f"[0:v]{vf}[b];[b][1:v]overlay", "-frames:v", "1", f"{D}/s{i and 1}.jpg"], check=True)
    sys.exit()
with open(f"{D}/c.txt", "w") as fo:
    fr0 = 0
    for i, (a, b, c, col) in enumerate(caps):
        card(c, col).save(f"{D}/c{i}.png", compress_level=1); e = round((caps[i+1][0] if i + 1 < len(caps) else TOT) * FPS); fo.write(f"file c{i}.png\nduration {(e - fr0) / FPS:.5f}\n"); fr0 = e
    fo.write(f"file c{len(caps)-1}.png\n")
sf.write(f"{D}/v.wav", np.concatenate(wav), sr)
subprocess.run(["python3", "hope_music.py", f"{D}/m.wav", f"{TOT + .5:.2f}", str(S.get("seed", 1))], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{D}/v.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", "48000", f"{D}/v48.wav"], check=True)
out = f"share/out/{ID}.mp4"; os.makedirs("share/out", exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ss), "-i", src, "-f", "concat", "-safe", "0", "-i", f"{D}/c.txt", "-i", f"{D}/v48.wav", "-i", f"{D}/m.wav", "-filter_complex",
  f"[0:v]{vf}[b];[1:v]fps={FPS},format=rgba[o];[b][o]overlay=eof_action=repeat[v];[3:a]volume=-15dB[m];[2:a]apad[vo];[vo][m]amix=inputs=2:duration=shortest:normalize=0,volume=0.6dB,alimiter=limit=0.89:level=false[a]",
  "-map", "[v]", "-map", "[a]", "-t", f"{TOT:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "3M", "-bufsize", "6M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart", out + ".part.mp4"], check=True)
os.replace(out + ".part.mp4", out); print("DONE", out, os.path.getsize(out))
