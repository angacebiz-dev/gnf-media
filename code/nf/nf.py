"""New-format long-form engine (Dec 3, 2026): quiz / guided prayer / words-of-Jesus.
usage: python3 nf.py <spec.json> <outdir>   -> <outdir>/<id>.mp4 (1920x1080, 24 fps, H.264 + AAC)
Each segment = one still card (warm photo/painting + text) + optional Kokoro narration.
segment keys: img, focus [x,y], bright, card{kicker,title,body,ref,options[],hl,big,lower,style}, say, pre, hold, dur, tick, fade
"""
import json, sys, os, re, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT + "/car")
from car_common import SERIF_B, SERIF_I, SANS, SANS_B, BLACK, GOLD, YELLOW
W, H, FPS, SR = 1920, 1080, 24, 24000
spec = json.load(open(sys.argv[1])); OD = sys.argv[2]; os.makedirs(OD, exist_ok=True)
TMP = f"{OD}/{spec['id']}_parts"; os.makedirs(TMP, exist_ok=True)
F = {}
def fnt(p, s):
    if (p, s) not in F: F[(p, s)] = ImageFont.truetype(p, s)
    return F[(p, s)]
def wrap(d, text, f, width):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split():
            t = (line + " " + w).strip()
            if d.textlength(t, font=f) <= width: line = t
            else: out.append(line); line = w
        out.append(line)
    return out
def fit(d, text, path, start, width, maxlines):
    s = start
    while s > 30:
        f = fnt(path, s)
        if len(wrap(d, text, f, width)) <= maxlines: return f
        s -= 4
    return fnt(path, 30)
def draw_lines(c, lines, f, y, fill, center=True, gap=1.18, stroke=0, x0=None):
    d = ImageDraw.Draw(c); lh = int(f.size * gap)
    for i, l in enumerate(lines):
        w = d.textlength(l, font=f); x = (W - w) / 2 if center else x0
        d.text((x, y + i * lh), l, font=f, fill=fill, stroke_width=stroke, stroke_fill=(10, 10, 10))
    return y + len(lines) * lh
def background(path, focus, bright, fitmode=False):
    im = Image.open(ROOT + "/" + path).convert("RGB")
    if fitmode:   # painting shown whole over a blurred, darkened copy of itself
        sc = max(W / im.width, H / im.height); bgi = im.resize((round(im.width * sc) + 1, round(im.height * sc) + 1)).crop((0, 0, W, H))
        bgi = ImageEnhance.Brightness(bgi.filter(ImageFilter.GaussianBlur(40))).enhance(0.45)
        s2 = min(W * 0.92 / im.width, H * 0.96 / im.height); fg = im.resize((int(im.width * s2), int(im.height * s2)), Image.LANCZOS)
        fg = ImageEnhance.Brightness(fg).enhance(bright)
        bgi.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2)); return bgi
    sc = max(W / im.width, H / im.height); im = im.resize((round(im.width * sc) + 1, round(im.height * sc) + 1), Image.LANCZOS)
    fx, fy = focus; x0 = min(max(0, int(fx * im.width - W / 2)), im.width - W); y0 = min(max(0, int(fy * im.height - H / 2)), im.height - H)
    im = im.crop((x0, y0, x0 + W, y0 + H)); im = ImageEnhance.Brightness(im).enhance(bright)
    return Image.blend(im, Image.new("RGB", (W, H), (255, 214, 160)), 0.05)
def scrim(c, box, a=150, r=40):
    ov = Image.new("L", (W, H), 0); ImageDraw.Draw(ov).rounded_rectangle(box, r, fill=a); ov = ov.filter(ImageFilter.GaussianBlur(28))
    c.paste(Image.new("RGB", (W, H), (12, 10, 8)), (0, 0), ov)
def card(seg, fn):
    c = background(seg.get("img", spec["default_img"]), seg.get("focus", (0.5, 0.5)), seg.get("bright", spec.get("bright", 0.8)), seg.get("fit", False))
    k = seg.get("card", {}); d = ImageDraw.Draw(c); st = k.get("style", "center")
    if st == "lower":   # prayer / words: text in the lower part, image breathes on top
        body = k.get("body", ""); f = fit(d, body, SERIF_I, 64, 1500, 4); lines = wrap(d, body, f, 1500)
        h = len(lines) * int(f.size * 1.18) + (80 if k.get("ref") else 0) + (60 if k.get("kicker") else 0)
        y = H - 110 - h; scrim(c, (150, y - 50, W - 150, H - 60), 150)
        if k.get("kicker"): draw_lines(c, [k["kicker"].upper()], fnt(SANS_B, 30), y, GOLD); y += 60
        if k.get("ref"): draw_lines(c, [k["ref"]], fnt(SANS_B, 52), y, YELLOW, stroke=3); y += 80
        draw_lines(c, lines, f, y, (255, 255, 255), stroke=1)
    else:
        parts = []
        if k.get("kicker"): parts.append(("kicker", [k["kicker"].upper()], fnt(SANS_B, 34), GOLD))
        if k.get("big"): parts.append(("big", [str(k["big"])], fnt(BLACK, 300), YELLOW))
        if k.get("title"):
            f = fit(d, k["title"], BLACK, 92, 1560, 3); parts.append(("title", wrap(d, k["title"], f, 1560), f, (255, 255, 255)))
        if k.get("ref"): parts.append(("ref", [k["ref"]], fnt(SANS_B, 58), YELLOW))
        if k.get("body"):
            f = fit(d, k["body"], SERIF_I, 64, 1500, 6); parts.append(("body", wrap(d, k["body"], f, 1500), f, (255, 255, 255)))
        opts = k.get("options") or []
        total = sum(len(p[1]) * int(p[2].size * 1.18) + 26 for p in parts) + len(opts) * 96
        y = (H - total) / 2 + k.get("dy", 0)
        scrim(c, (130, y - 60, W - 130, y + total + 50), 165)
        for kind, lines, f, col in parts:
            y = draw_lines(c, lines, f, y, col, stroke=3 if kind in ("ref", "big") else 1) + 26
        for i, o in enumerate(opts):
            hl = k.get("hl"); dim = hl is not None and i != hl
            box = (420, y, W - 420, y + 80)
            dd = ImageDraw.Draw(c)
            dd.rounded_rectangle(box, 18, fill=(250, 232, 70) if hl == i else (40, 36, 30), outline=(238, 206, 140), width=3)
            col = (20, 20, 20) if hl == i else ((150, 145, 135) if dim else (255, 255, 255))
            dd.text((box[0] + 34, y + 14), f"{'ABCD'[i]}   {o}", font=fnt(SANS_B, 44), fill=col)
            y += 96
    if k.get("lower"):
        draw_lines(c, [k["lower"]], fnt(SANS_B, 36), H - 90, (240, 240, 240), stroke=3)
    d = ImageDraw.Draw(c); d.text((40, 30), "GOD NO FILTER", font=fnt(SANS_B, 26), fill=(245, 245, 245), stroke_width=2, stroke_fill=(10, 10, 10))
    c.save(fn, quality=93)
# ---- voice
SUBS = [("LORD", "Lord"), ("Magi", "May-jye"), ("Phanuel", "Fan-yoo-el"), ("Asher", "Ash-er"), ("Immanuel", "Ih-man-yoo-el"), ("Gentiles", "Jen-tiles"),
        ("Hades", "Hay-deez"), ("Zebedee", "Zeb-uh-dee"), ("Jairus", "Jye-rus"), ("myrrh", "mur"), ("frankincense", "frank-in-sense"), ("Judea", "Joo-dee-uh"),
        ("Caesar Augustus", "Seezer Aw-gus-tus"), ("Augustus", "Aw-gus-tus"), ("countenance", "count-en-ance"), ("…", "."), ("—", ", "), ("’", "'"), ("‘", "")]
def spoken(t):
    for a, b in SUBS: t = t.replace(a, b)
    return re.sub(r"[\"“”]", "", t)
from kokoro_onnx import Kokoro
K = Kokoro(ROOT + "/models/kokoro-v1.0.onnx", ROOT + "/models/voices-v1.0.bin")
def say(text):
    a, sr = K.create(spoken(text), voice=spec.get("voice", "am_michael"), speed=spec.get("speed", 0.95), lang="en-us")
    if sr != SR: raise SystemExit("sr")
    return a.astype(np.float32)
def tick():
    t = np.arange(int(0.08 * SR)) / SR
    return (0.25 * np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 45)).astype(np.float32)
# ---- build
voice, parts, total = [], [], 0.0
for i, seg in enumerate(spec["segments"]):
    fn = f"{TMP}/s{i:03d}.jpg"; card(seg, fn)
    pre = seg.get("pre", 0.4 if seg.get("say") else 0.0)
    a = say(seg["say"]) if seg.get("say") else np.zeros(0, np.float32)
    d = max(seg.get("dur", 0), pre + len(a) / SR + seg.get("hold", spec.get("hold", 0.8)))
    n = int(round(d * FPS)); d = n / FPS
    buf = np.zeros(int(round(d * SR)), np.float32)
    s0 = int(pre * SR); buf[s0:s0 + len(a)] = a[:len(buf) - s0]
    if seg.get("tick"): tk = tick(); buf[:len(tk)] += tk
    voice.append(buf); total += d
    fade = seg.get("fade", spec.get("fade", 0))
    vf = f"scale={W}:{H},format=yuv420p" + (f",fade=in:0:{int(fade*FPS)},fade=out:{n-int(fade*FPS)}:{int(fade*FPS)}" if fade else "")
    p = f"{TMP}/p{i:03d}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", fn, "-frames:v", str(n), "-vf", vf,
                    "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "20", "-r", str(FPS), p], check=True)
    parts.append(p)
    print(f"seg {i} {d:.1f}s", flush=True)
sf.write(f"{TMP}/voice.wav", np.concatenate(voice), SR)
open(f"{TMP}/list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/video.mp4"], check=True)
subprocess.run(["python3", ROOT + "/car/hope_music.py", f"{TMP}/music.wav", f"{total + 2:.1f}", str(spec.get("seed", 7))], check=True, capture_output=True)
mdb = spec.get("music_db", -21)
out = f"{OD}/{spec['id']}.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{TMP}/video.mp4", "-i", f"{TMP}/voice.wav", "-i", f"{TMP}/music.wav", "-filter_complex",
                f"[1:a]aresample=48000,volume=1.0[v];[2:a]volume={mdb}dB[m];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total:.2f}", out], check=True)
print("DONE", out, f"{total/60:.1f} min", os.path.getsize(out))
