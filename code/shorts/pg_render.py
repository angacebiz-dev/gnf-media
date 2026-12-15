"""Animated-still Short renderer (penguin series, Dec 14 2026).
usage: python3 pg_render.py <dir> <imgdir> <out.mp4>
<dir> has beats.json + voice.wav from doclf/doc_voice.py. <imgdir>/<key>.png = one picked image per @key.
Full-bleed 1080x1920, slow push-in per image, 3-4 word captions, verse ref label, soft music under the voice."""
import json, sys, os, subprocess, re, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

DIR, IMG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H, FPS = 1080, 1920, 30
M = "fonts/fontsource-montserrat-5.3.0/package/files/"
BLACK, SANS_B = M + "montserrat-latin-900-normal.woff", M + "montserrat-latin-700-normal.woff"
beats = json.load(open(f"{DIR}/beats.json"))
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{DIR}/voice.wav"]).decode())

# --- image segments
segs = []
for b in beats:
    if b["img"]["new"] or not segs: segs.append(dict(key=b["img"]["key"], t0=b["t"] if segs else 0.0))
for i, s in enumerate(segs): s["t1"] = segs[i + 1]["t0"] if i + 1 < len(segs) else dur
def load(key):
    im = cv2.cvtColor(np.array(Image.open(f"{IMG}/{key}.png").convert("RGB")), cv2.COLOR_RGB2BGR)
    sc = max(W / im.shape[1], H / im.shape[0]) * 1.12          # headroom for the push-in
    return cv2.resize(im, (round(im.shape[1] * sc), round(im.shape[0] * sc)), interpolation=cv2.INTER_LANCZOS4)
cache = {}
random.seed(4)
for s in segs:
    s["img"] = cache.setdefault(s["key"], load(s["key"]))
    s["dir"] = random.choice([(-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1)])

# --- captions: split each beat into 3-4 word chunks, timed by characters
def clean(t): return re.sub(r'[\"“”]', "", t.replace("...", "")).strip()
caps = []
for b in beats:
    words = clean(b["text"]).split()
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or (len(cur) >= 2 and w[-1] in ".,?!;:"): chunks.append(" ".join(cur)); cur = []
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
for c in caps:
    c["im"] = cap_img(c["text"]); c["ri"] = ref_img(c["ref"]) if c["ref"] else None
def blend(frame, rgba, cx, cy):
    h, w = rgba.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    a = rgba[:, :, 3:4].astype(np.float32) / 255.0
    roi = frame[y0:y0 + h, x0:x0 + w].astype(np.float32)
    frame[y0:y0 + h, x0:x0 + w] = (roi * (1 - a) + rgba[:, :, 2::-1].astype(np.float32) * a).astype(np.uint8)

# --- render frames
tmp = f"{DIR}/pg_video.mp4"
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
N = int(dur * FPS)
for n in range(N):
    t = n / FPS
    si = next(i for i, s in enumerate(segs) if t < s["t1"] or i == len(segs) - 1)
    s = segs[si]; u = (t - s["t0"]) / max(0.01, s["t1"] - s["t0"])
    u = u * u * (3 - 2 * u)
    img = s["img"]; ih, iw = img.shape[:2]
    z = 1.0 + 0.10 * u                                         # push-in
    cw, ch = W * (iw / W / 1.12) / z * 1.12 / (iw / W), 0      # placeholder (unused)
    vw, vh = iw / z, iw / z * H / W
    if vh > ih: vh = ih; vw = ih * W / H
    dx, dy = s["dir"]
    x0 = (iw - vw) / 2 + dx * (iw - vw) / 2 * (u - 0.5) * 0.8
    y0 = (ih - vh) / 2 + dy * (ih - vh) / 2 * (u - 0.5) * 0.8
    M_ = np.float32([[W / vw, 0, -x0 * W / vw], [0, H / vh, -y0 * H / vh]])
    fr = cv2.warpAffine(img, M_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # cross-fade into the next image over the last 0.35 s
    if si + 1 < len(segs) and s["t1"] - t < 0.35:
        a = 1 - (s["t1"] - t) / 0.35; nx = segs[si + 1]["img"]; nh, nw = nx.shape[:2]
        vw2, vh2 = nw, nw * H / W
        if vh2 > nh: vh2 = nh; vw2 = nh * W / H
        M2 = np.float32([[W / vw2, 0, -(nw - vw2) / 2 * W / vw2], [0, H / vh2, -(nh - vh2) / 2 * H / vh2]])
        fr = cv2.addWeighted(fr, 1 - a, cv2.warpAffine(nx, M2, (W, H), flags=cv2.INTER_LINEAR), a, 0)
    for c in caps:
        if c["t0"] <= t < c["t1"]:
            blend(fr, c["im"], W / 2, 1420)
            if c["ri"] is not None: blend(fr, c["ri"], W / 2, 1300)
            break
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait()

# --- music + mix
mus = f"{DIR}/pg_music.wav"
subprocess.run(["python3", "car/hope_music.py", mus, f"{dur + 0.5:.2f}", "7"], check=True, capture_output=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", f"{DIR}/voice.wav", "-i", mus, "-filter_complex",
                "[2:a]volume=-21dB[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", OUT], check=True)
print("OK", OUT, round(dur, 1), "s", len(segs), "images", len(caps), "captions")
