"""Numbered-list reel (Closer-to-Jesus style) for GNF.
usage: python3 make_reel.py <batch.json> <key> <bg.png> <out.mp4> [music_seed]
States: title -> lines revealed one by one -> end card. 1080x1920, 30 fps.
"""
import sys, json, os, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

M = "/home/claude/gnf/fonts/fontsource-montserrat-5.3.0/package/files/"
F = lambda w, s: ImageFont.truetype(M + f"montserrat-latin-{w}-normal.woff", s)
W, H = 1080, 1920
X0, X1 = 80, 930            # keep clear of right-side buttons
TOP, BOT = 250, 1540        # keep clear of bottom captions
GOLD = (255, 205, 90); WHITE = (255, 255, 255)

batch, key, bgp, outp = sys.argv[1:5]
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 3
V = next(v for v in json.load(open(batch)) if v["key"] == key)
work = f"/tmp/reel_{key}"; os.makedirs(work, exist_ok=True)

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def layout(scale):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    tf = F(900, int(78 * scale)); lf = F(800, int(46 * scale)); rf = F(700, int(32 * scale))
    title = wrap(d, V["title"], tf, X1 - X0)
    y = TOP; items = []
    th = [(t, y + i * int(tf.size * 1.12)) for i, t in enumerate(title)]
    y += len(title) * int(tf.size * 1.12) + int(40 * scale)
    for n, (txt, ref) in enumerate(V["lines"], 1):
        ls = wrap(d, f"{n}. {txt}", lf, X1 - X0)
        blk = [(l, y + i * int(lf.size * 1.18)) for i, l in enumerate(ls)]
        y += len(ls) * int(lf.size * 1.18)
        items.append((blk, (ref, y + 2)))
        y += int(rf.size * 1.25) + int(22 * scale)
    return tf, lf, rf, th, items, y

scale = 1.0
while True:
    tf, lf, rf, th, items, yend = layout(scale)
    if yend <= BOT or scale < 0.6: break
    scale -= 0.03

def shadow_text(base, xy, text, font, fill):
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.text((xy[0] + 3, xy[1] + 4), text, font=font, fill=(0, 0, 0, 200))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(base).text(xy, text, font=font, fill=fill + (255,), stroke_width=2, stroke_fill=(0, 0, 0, 255))

def state(k, end=False):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # darkening gradient so text always reads
    g = Image.new("L", (1, H))
    for y in range(H): g.putpixel((0, y), int(150 + 60 * abs(y - H / 2) / (H / 2)))
    im = Image.composite(Image.new("RGBA", (W, H), (5, 5, 12, 255)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), g.resize((W, H)).point(lambda a: int(a * 0.75)))
    for t, y in th: shadow_text(im, (X0, y), t, tf, WHITE)
    ly = th[-1][1] + int(tf.size * 1.12) + 6
    ImageDraw.Draw(im).rectangle([X0, ly, X0 + 160, ly + 7], fill=GOLD + (255,))
    for i in range(k):
        blk, (ref, ry) = items[i]
        for l, y in blk: shadow_text(im, (X0, y), l, lf, WHITE)
        shadow_text(im, (X0 + 38, ry), ref, rf, GOLD)
    small = F(600, 26)
    ImageDraw.Draw(im).text((X0, TOP - 70), "@GODNOFILTER  ·  Scripture: BSB  ·  AI-generated images", font=small, fill=(255, 255, 255, 190))
    if end:
        dim = Image.new("RGBA", (W, H), (0, 0, 0, 205)); im.alpha_composite(dim)
        ef = F(900, 64); d = ImageDraw.Draw(im)
        ls = wrap(d, V["end"], ef, X1 - X0)
        y0 = H // 2 - len(ls) * 80 // 2 - 60
        for i, l in enumerate(ls):
            w = d.textlength(l, font=ef); shadow_text(im, ((W - w) / 2, y0 + i * 80), l, ef, WHITE)
        hf = F(800, 36); t = "Comment below 👇".replace("👇", "")
        w = d.textlength(t, font=hf); shadow_text(im, ((W - w) / 2, y0 + len(ls) * 80 + 30), t, hf, GOLD)
    return im

# timing
n = len(V["lines"]); longq = any("“" in t for t, _ in V["lines"])
per = 2.6 if longq else (1.75 if n >= 10 else 2.1)
durs = [1.6] + [per] * n + [3.4]
files = []
for k in range(n + 1):
    p = f"{work}/s{k:02d}.png"; state(k).save(p); files.append(p)
p = f"{work}/end.png"; state(n, end=True).save(p); files.append(p)
total = sum(durs)
with open(f"{work}/list.txt", "w") as f:
    for p, d in zip(files, durs): f.write(f"file '{p}'\nduration {d}\n")
    f.write(f"file '{files[-1]}'\n")

# music
mus = f"{work}/m.wav"
subprocess.run(["python3", "/home/claude/gnf/car/hope_music.py", mus, str(total + 1), str(seed)], check=True)

# background: cover-fit + slow push-in, overlays via concat
fr = 30; N = int(total * fr)
vf = (f"[0:v]scale=1188:2112:force_original_aspect_ratio=increase,crop=1188:2112,"
      f"zoompan=z='1+0.08*on/{N}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s={W}x{H}:fps={fr},format=yuv420p[bg];"
      f"[1:v]format=rgba,fps={fr}[ov];[bg][ov]overlay=0:0:shortest=1,fade=t=in:st=0:d=0.4,fade=t=out:st={total-0.6:.2f}:d=0.6[v];"
      f"[2:a]volume=-6dB,afade=t=in:d=1,afade=t=out:st={total-1.5:.2f}:d=1.5,loudnorm=I=-16:TP=-1.5[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(fr), "-t", f"{total:.2f}", "-i", bgp,
                "-f", "concat", "-safe", "0", "-i", f"{work}/list.txt", "-i", mus,
                "-filter_complex", vf, "-map", "[v]", "-map", "[a]", "-t", f"{total:.2f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
                "-movflags", "+faststart", outp], check=True)
print(outp, f"{total:.1f}s", "scale", round(scale, 2))
