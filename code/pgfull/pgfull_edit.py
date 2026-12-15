"""Animated penguin story edit (Dec 14 2026): Wan 2.2 clips cut to narration beats + captions + music.
python3 pgfull_edit.py <dir> <clipdir> <out.mp4>   (<clipdir>/<key>.mp4, one per @key; [test t1,t2] for stills)"""
import json, sys, subprocess, re, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
DIR, CL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS = 1080, 1920, 24
M = "fonts/fontsource-montserrat-5.3.0/package/files/"
BLACK, SANS_B = M + "montserrat-latin-900-normal.woff", M + "montserrat-latin-700-normal.woff"
beats = json.load(open(f"{DIR}/beats.json"))
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{DIR}/voice.wav"]).decode())
segs = []
for b in beats:
    if b["img"]["new"] or not segs: segs.append(dict(key=b["img"]["key"], t0=max(0.0, b["t"] - 0.12) if segs else 0.0))
for i, s in enumerate(segs): s["t1"] = segs[i + 1]["t0"] if i + 1 < len(segs) else dur
_c = {}
def clip(key):
    if key not in _c:
        if len(_c) > 3: _c.pop(next(iter(_c)))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", (f"{CL}/{key}.mp4" if os.path.exists(f"{CL}/{key}.mp4") else f"{CL}/{key}_00001_.webm"), "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        _c[key] = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return _c[key]
def seg_frame(s, t):
    a = clip(s["key"]); n = len(a); avail = (n - 1) / FPS; d = s["t1"] - s["t0"]
    sp = min(1.0, avail / d) if d > 0 else 1.0
    x = min((t - s["t0"]) * sp * FPS, n - 1); i = int(x); w = x - i
    if w < 0.05 or i + 1 >= n: return a[i].copy()
    return cv2.addWeighted(a[i], 1 - w, a[i + 1], w, 0)
def clean(t): return re.sub(r'[\"“”]', "", t.replace("...", "")).strip()
caps = []
for b in beats:
    words = clean(b["text"]).split(); chunks, cur = [], []
    for w_ in words:
        cur.append(w_)
        if len(cur) >= 4 or (len(cur) >= 2 and w_[-1] in ".,?!;:"): chunks.append(" ".join(cur)); cur = []
    if cur: chunks.append(" ".join(cur))
    tot = sum(len(c) for c in chunks); t = b["t"]; span = b["end"] - b["t"]
    for c in chunks:
        d = span * len(c) / tot; caps.append(dict(t0=t, t1=t + d, text=c, ref=b["ref"])); t += d
def cap_img(text, size=84):
    f = ImageFont.truetype(BLACK, size); d = ImageDraw.Draw(Image.new("L", (1, 1)))
    while d.textlength(text.upper(), font=f) > 960 and size > 50: size -= 4; f = ImageFont.truetype(BLACK, size)
    tw = int(d.textlength(text.upper(), font=f)); asc, desc = f.getmetrics()
    im = Image.new("RGBA", (tw + 80, asc + desc + 60), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.text((40, 30), text.upper(), font=f, fill=(255, 255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.6)))
    return np.array(Image.alpha_composite(sh, im))
def ref_img(text):
    f = ImageFont.truetype(SANS_B, 54); d = ImageDraw.Draw(Image.new("L", (1, 1)))
    tw = int(d.textlength(text, font=f)); asc, desc = f.getmetrics()
    im = Image.new("RGBA", (tw + 60, asc + desc + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((30, 20), text, font=f, fill=(250, 232, 70, 255), stroke_width=6, stroke_fill=(0, 0, 0, 255))
    return np.array(im)
for c in caps: c["im"] = cap_img(c["text"]); c["ri"] = ref_img(c["ref"]) if c["ref"] else None
def blend(fr, rgba, cx, cy):
    h, w = rgba.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    a = rgba[:, :, 3:4].astype(np.float32) / 255.0; roi = fr[y0:y0 + h, x0:x0 + w].astype(np.float32)
    fr[y0:y0 + h, x0:x0 + w] = (roi * (1 - a) + rgba[:, :, 2::-1].astype(np.float32) * a).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W]; rr = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
VIG = (1 - np.clip((rr - 0.65) * 1.2, 0, 1) ** 1.7 * 0.55)[:, :, None].astype(np.float32)
def frame(t):
    si = next(i for i, s in enumerate(segs) if t < s["t1"] or i == len(segs) - 1); s = segs[si]
    fr = seg_frame(s, t)
    if si > 0 and t - s["t0"] < 0.16:
        fr = cv2.addWeighted(seg_frame(segs[si - 1], t), 1 - (t - s["t0"]) / 0.16, fr, (t - s["t0"]) / 0.16, 0)
    bl = cv2.GaussianBlur(fr, (0, 0), 1.6); fr = cv2.addWeighted(fr, 1.45, bl, -0.45, 0)
    fr = (fr.astype(np.float32) * VIG).astype(np.uint8)
    for c in caps:
        if c["t0"] <= t < c["t1"]:
            blend(fr, c["im"], W / 2, 1420)
            if c["ri"] is not None: blend(fr, c["ri"], W / 2, 1300)
            break
    if t < 0.25: fr = (fr * (t / 0.25)).astype(np.uint8)
    if t > dur - 0.6: fr = (fr * max(0, (dur - t) / 0.6)).astype(np.uint8)
    return fr
if len(sys.argv) > 4 and sys.argv[4] == "test":
    for x in sys.argv[5].split(","): cv2.imwrite(f"/tmp/pgf_{float(x):06.2f}.jpg", frame(float(x)))
    sys.exit()
tmp = f"{DIR}/v.mp4"
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
for n in range(int(dur * FPS)): p.stdin.write(frame(n / FPS).tobytes())
p.stdin.close(); p.wait()
mus = f"{DIR}/music.wav"
subprocess.run(["python3", "car/hope_music.py", mus, f"{dur + 0.5:.2f}", "7"], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", f"{DIR}/voice.wav", "-i", mus, "-filter_complex",
                "[2:a]volume=-21dB[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", OUT], check=True)
print("OK", OUT, round(dur, 1), "s", len(segs), "shots", len(caps), "captions")
