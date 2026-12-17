"""GNF Facebook/Instagram image posts. python3 make_cards.py cards.json bgdir outdir
bg keys: pN/qN -> <bgdir>/pN_00001_.png ; lN -> listicle stills gnf_list/lN_00001_.png
Writes <id>.jpg (1080x1350) and, if "story" set, <id>_story.jpg (1080x1920)."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

M = "/home/claude/gnf/fonts/fontsource-montserrat-5.3.0/package/files/"
F = lambda w, s: ImageFont.truetype(M + f"montserrat-latin-{w}-normal.woff", s)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
for c in ["/home/claude/gnf/fonts/Lora-Italic.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"]:
    if os.path.exists(c): SERIF = c; break
GOLD = (255, 205, 90); WHITE = (255, 255, 255)
cards, BGD, OUT = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
LIST = "/mnt/user-data/uploads/CGNF/ComfyUI_windows_portable/ComfyUI/output/gnf_list/"

def bg(key, W, H, cy=0.5):
    p = (BGD + f"/{key}_00001_.png") if key[0] in "pq" else (LIST + f"{key}_00001_.png")
    im = Image.open(p).convert("RGB"); r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
    x, y = (im.width - W) // 2, int((im.height - H) * cy)
    im = im.crop((x, y, x + W, y + H))
    return ImageEnhance.Color(im).enhance(1.1)

def wrap(d, text, font, maxw):
    out, cur = [], ""
    for w in text.split(" "):  # a non-breaking space keeps words together
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def shadow(im, xy, text, font, fill, anchor="la", sw=0):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 4), text, font=font, fill=(0, 0, 0, 210), anchor=anchor, stroke_width=sw)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(im).text(xy, text, font=font, fill=fill + (255,), anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0, 255))

def darken(im, a):
    ov = Image.new("RGBA", im.size, (8, 8, 16, int(255 * a))); im = im.convert("RGBA"); im.alpha_composite(ov); return im

def brand(im, W, H):
    d = ImageDraw.Draw(im); f = F(700, 26)
    d.text((W / 2, H - (260 if H > 1500 else 70)), "GOD NO FILTER  ·  Scripture: BSB", font=f, fill=(255, 255, 255, 200), anchor="mm")

def card(c, W, H):
    im = darken(bg(c["bg"], W, H, c.get("cy", 0.5)), c.get("dark", 0.52)); d = ImageDraw.Draw(im); M0 = 90; mw = W - 2 * M0
    if c["type"] == "verse":
        size = 88 if len(c["text"]) < 80 else 70
        while True:
            f = ImageFont.truetype(SERIF, size); ls = wrap(d, "\u201c" + c["text"] + "\u201d", f, mw)
            lh = int(size * 1.32)
            if len(ls) * lh < H * 0.55 or size < 40: break
            size -= 3
        y = (H - len(ls) * lh) / 2 - 40
        for i, l in enumerate(ls): shadow(im, (W / 2, y + i * lh), l, f, WHITE, "ma")
        yb = y + len(ls) * lh + 30
        d.rectangle([W / 2 - 60, yb, W / 2 + 60, yb + 5], fill=GOLD + (255,))
        shadow(im, (W / 2, yb + 30), c["ref"].upper(), F(800, 40), GOLD, "ma")
    elif c["type"] == "list":
        tf = F(900, 64); ts = wrap(d, c["title"], tf, mw); y = 150 if H > 1500 else 110
        for i, l in enumerate(ts): shadow(im, (W / 2, y + i * 76), l, tf, WHITE, "ma", 2)
        y += len(ts) * 76 + 20
        d.rectangle([W / 2 - 80, y, W / 2 + 80, y + 6], fill=GOLD + (255,)); y += 50
        n = len(c["lines"]); avail = (H - 170) - y; step = min(150, avail / n)
        lf = F(800, int(min(50, step * 0.42))); rf = F(700, int(min(34, step * 0.28)))
        for i, (t, r) in enumerate(c["lines"]):
            ls = wrap(d, t, lf, mw)
            shadow(im, (W / 2, y), ls[0] if len(ls) == 1 else t, lf if len(ls) == 1 else F(800, int(lf.size * 0.82)), WHITE, "ma", 2)
            shadow(im, (W / 2, y + lf.size * 1.15), r, rf, GOLD, "ma")
            y += step
    elif c["type"] == "prayer":
        tf = F(900, 50); y = 200 if H > 1500 else 150
        for i, l in enumerate(wrap(d, c["title"], tf, mw)): shadow(im, (W / 2, y + i * 62), l, tf, GOLD, "ma", 2); y2 = y + (i + 1) * 62
        f = ImageFont.truetype(SERIF, 54); ls = wrap(d, c["text"], f, mw); lh = 74
        y = max(y2 + 70, (H - len(ls) * lh) / 2)
        for i, l in enumerate(ls): shadow(im, (W / 2, y + i * lh), l, f, WHITE, "ma")
        shadow(im, (W / 2, y + len(ls) * lh + 40), c["ref"].upper(), F(800, 36), GOLD, "ma")
    elif c["type"] == "question":
        f = F(900, 86); ls = wrap(d, c["text"], f, mw); lh = 104
        y = (H - len(ls) * lh) / 2 - 30
        for i, l in enumerate(ls): shadow(im, (W / 2, y + i * lh), l, f, WHITE, "ma", 2)
        shadow(im, (W / 2, y + len(ls) * lh + 40), "Tell us in the comments", F(700, 40), GOLD, "ma")
    brand(im, W, H)
    return im.convert("RGB")

for c in cards:
    card(c, 1080, 1350).save(f"{OUT}/{c['id']}.jpg", quality=92)
    if c.get("story"): card(c, 1080, 1920).save(f"{OUT}/{c['id']}_story.jpg", quality=92)
print("ok", len(cards))
