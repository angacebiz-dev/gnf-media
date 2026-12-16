"""VERTICAL master (1080x1920, no fades) from the same beats. Based on: Long-form 16:9 animated story edit (Dec 15 2026). python3 adam_edit.py <dir> <clipdir> <out.mp4> [test t1,t2]
Clips: <clipdir>/<key>_00001_.webm (+ optional <key>b_00001_.webm = second half of a long beat)."""
import json, sys, subprocess, re, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
DIR, CL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS = 1920, 1080, 24
OW, OH = 1080, 1920
M = "fonts/fontsource-montserrat-5.3.0/package/files/"
BOLD, SEMI = M + "montserrat-latin-800-normal.woff", M + "montserrat-latin-700-normal.woff"
if not os.path.exists(BOLD): BOLD = M + "montserrat-latin-900-normal.woff"
beats = json.load(open(f"{DIR}/beats.json"))
vdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{DIR}/voice.wav"]).decode())
TAIL = 6.0; dur = vdur + TAIL
def cpath(k):
    for c in (f"{CL}/{k}_00001_.webm", f"{CL}/{k}.mp4"):
        if os.path.exists(c): return c
    return None
segs = []
for i, b in enumerate(beats):
    t0 = 0.0 if i == 0 else max(0.0, b["t"] - 0.15)
    t1 = (beats[i + 1]["t"] - 0.15) if i + 1 < len(beats) else dur
    k = b["img"]["key"]
    if cpath(k + "b") and t1 - t0 > 6.0:
        mid = t0 + (t1 - t0) / 2; segs += [dict(key=k, t0=t0, t1=mid), dict(key=k + "b", t0=mid, t1=t1)]
    else: segs.append(dict(key=k, t0=t0, t1=t1))
_c = {}
def clip(key):
    if key not in _c:
        if len(_c) > 3: _c.pop(next(iter(_c)))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", cpath(key), "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        _c[key] = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return _c[key]
def seg_frame(s, t):
    a = clip(s["key"]); n = len(a); avail = (n - 1) / FPS; d = s["t1"] - s["t0"]
    sp = min(1.0, avail / d) if d > 0 else 1.0
    x = min((t - s["t0"]) * sp * FPS, n - 1); i = int(x); w = x - i
    if w < 0.05 or i + 1 >= n: return a[i].copy()
    return cv2.addWeighted(a[i], 1 - w, a[i + 1], w, 0)
def clean(t): return re.sub(r'[\"“”]', "", t.replace("...", "…")).strip()
caps = []
for b in beats:
    words = clean(b["text"]).split(); chunks, cur = [], []
    for w_ in words:
        cur.append(w_)
        if len(cur) >= 7 or (len(cur) >= 3 and w_[-1] in ".,?!;:…"): chunks.append(" ".join(cur)); cur = []
    if cur: chunks.append(" ".join(cur))
    tot = sum(len(c) for c in chunks); t = b["t"]; span = b["end"] - b["t"]
    for c in chunks:
        d = span * len(c) / tot; caps.append(dict(t0=t, t1=t + d - 0.05, text=c, ref=b["ref"])); t += d
def txt_img(text, font, size, fill, sw):
    f = ImageFont.truetype(font, size); d = ImageDraw.Draw(Image.new("L", (1, 1)))
    words = text.split(); lines = [""]
    for w_ in words:
        tt = (lines[-1] + " " + w_).strip()
        if d.textlength(tt, font=f) <= 960 or not lines[-1]: lines[-1] = tt
        else: lines.append(w_)
    tw = int(max(d.textlength(l, font=f) for l in lines)); asc, desc = f.getmetrics(); lh = asc + desc + 6
    im = Image.new("RGBA", (tw + 60, lh * len(lines) + 40), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        dd.text((30 + (tw - d.textlength(l, font=f)) / 2, 20 + i * lh), l, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.55)))
    return np.array(Image.alpha_composite(sh, im))
for c in caps:
    c["im"] = txt_img(c["text"], BOLD, 64, (255, 255, 255, 255), 7)
    c["ri"] = txt_img(c["ref"], SEMI, 44, (250, 220, 90, 255), 5) if c["ref"] else None
def blend(fr, rgba, cx, cy):
    h, w = rgba.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    a = rgba[:, :, 3:4].astype(np.float32) / 255.0; roi = fr[y0:y0 + h, x0:x0 + w].astype(np.float32)
    fr[y0:y0 + h, x0:x0 + w] = (roi * (1 - a) + rgba[:, :, 2::-1].astype(np.float32) * a).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W]; rr = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
VIG = (1 - np.clip((rr - 0.7) * 1.2, 0, 1) ** 1.7 * 0.45)[:, :, None].astype(np.float32)
def frame(t):
    si = next(i for i, s in enumerate(segs) if t < s["t1"] or i == len(segs) - 1); s = segs[si]
    fr = seg_frame(s, t)
    if si > 0 and t - s["t0"] < 0.2:
        a = (t - s["t0"]) / 0.2; fr = cv2.addWeighted(seg_frame(segs[si - 1], t), 1 - a, fr, a, 0)
    # background: blurred cover
    small = cv2.resize(fr[:, 420:1500], (135, 240), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 6); bg = cv2.resize(small, (OW, OH), interpolation=cv2.INTER_LINEAR)
    bg = (bg.astype(np.float32) * 0.45).astype(np.uint8)
    crop = fr[:, 240:1680]  # 4:3 center 1440x1080
    crop = cv2.resize(crop, (1080, 810), interpolation=cv2.INTER_AREA)
    bl = cv2.GaussianBlur(crop, (0, 0), 1.2); crop = cv2.addWeighted(crop, 1.3, bl, -0.3, 0)
    y0 = 470; bg[y0:y0 + 810] = crop
    for c in caps:
        if c["t0"] <= t < c["t1"]:
            h = c["im"].shape[0]; blend(bg, c["im"], OW / 2, 1290 + h / 2)
            if c["ri"] is not None: blend(bg, c["ri"], OW / 2, 1290 - 40)
            break
    return bg
if len(sys.argv) > 4 and sys.argv[4] == "test":
    for x in sys.argv[5].split(","): cv2.imwrite(f"/tmp/av_{float(x):06.1f}.jpg", frame(float(x)))
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for n in range(int(dur * FPS)): p.stdin.write(frame(n / FPS).tobytes())
p.stdin.close(); p.wait()
print("OK", OUT)
