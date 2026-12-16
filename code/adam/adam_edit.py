"""Long-form 16:9 animated story edit (Dec 15 2026). python3 adam_edit.py <dir> <clipdir> <out.mp4> [test t1,t2]
Clips: <clipdir>/<key>_00001_.webm (+ optional <key>b_00001_.webm = second half of a long beat)."""
import json, sys, subprocess, re, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
DIR, CL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS = 1920, 1080, 24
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
    tw = int(d.textlength(text, font=f)); asc, desc = f.getmetrics()
    im = Image.new("RGBA", (tw + 60, asc + desc + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((30, 20), text, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.55)))
    return np.array(Image.alpha_composite(sh, im))
for c in caps:
    c["im"] = txt_img(c["text"], BOLD, 54, (255, 255, 255, 255), 6)
    c["ri"] = txt_img(c["ref"], SEMI, 40, (250, 220, 90, 255), 5) if c["ref"] else None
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
    bl = cv2.GaussianBlur(fr, (0, 0), 1.4); fr = cv2.addWeighted(fr, 1.35, bl, -0.35, 0)
    fr = (fr.astype(np.float32) * VIG).astype(np.uint8)
    for c in caps:
        if c["t0"] <= t < c["t1"]:
            blend(fr, c["im"], W / 2, 975)
            if c["ri"] is not None: blend(fr, c["ri"], W / 2, 905)
            break
    if t < 0.4: fr = (fr * (t / 0.4)).astype(np.uint8)
    if t > dur - 1.5: fr = (fr * max(0, (dur - t) / 1.5)).astype(np.uint8)
    return fr
if len(sys.argv) > 4 and sys.argv[4] == "test":
    for x in sys.argv[5].split(","): cv2.imwrite(f"/tmp/ae_{float(x):06.1f}.jpg", frame(float(x)))
    sys.exit()
tmp = f"{DIR}/v.mp4"
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
for n in range(int(dur * FPS)): p.stdin.write(frame(n / FPS).tobytes())
p.stdin.close(); p.wait()
mus = f"{DIR}/music.wav"
subprocess.run(["python3", "car/hope_music.py", mus, f"{dur + 0.5:.2f}", "7"], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", f"{DIR}/voice.wav", "-i", mus, "-filter_complex",
                f"[1:a]apad=whole_dur={dur:.2f}[v];[2:a]volume=-22dB,afade=t=out:st={dur-3:.2f}:d=3[m];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-maxrate", "2000k", "-bufsize", "4000k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.2f}", "-movflags", "+faststart", OUT], check=True)
print("OK", OUT, round(dur, 1), "s", len(segs), "segments", len(caps), "captions")
