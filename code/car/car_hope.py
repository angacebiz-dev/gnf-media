"""HOPE carousel slides (Lodo, Nov 30: no ominous mood, every post ends in hope).
kinds: hook / verse (full verse + note) / hope (plain-language promise) / cta.
Warm, bright backgrounds: light vignette, no near-black edges.
usage: python3 car_hope.py <spec.json> <outdir>"""
import json, sys, os
from car_common import *

def warm_bg(path, focus, bright=0.92):
    im = Image.open(path).convert("RGB")
    im = ImageEnhance.Color(im).enhance(1.12); im = ImageEnhance.Contrast(im).enhance(1.03)
    sc = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * sc) + 1, round(im.height * sc) + 1), Image.LANCZOS)
    fx, fy = focus
    x0 = min(max(0, int(fx * im.width - W / 2)), im.width - W); y0 = min(max(0, int(fy * im.height - H / 2)), im.height - H)
    im = im.crop((x0, y0, x0 + W, y0 + H)); im = ImageEnhance.Brightness(im).enhance(bright)
    # gentle warm wash, soft vignette (edges at ~78%, never black)
    warm = Image.new("RGB", (W, H), (255, 214, 160)); im = Image.blend(im, warm, 0.07)
    v = Image.new("L", (W, H), 0); d = ImageDraw.Draw(v)
    d.ellipse((-W * 0.4, -H * 0.25, W * 1.4, H * 1.25), fill=255); v = v.filter(ImageFilter.GaussianBlur(240))
    dark = ImageEnhance.Brightness(im).enhance(0.62)
    return Image.composite(im, dark, v)

def bw_bg(path, focus, bright=0.85):
    """Somber black-and-white treatment for engravings (Lodo, Dec 4: try somber too)."""
    im = ImageOps.grayscale(Image.open(path).convert("RGB")); im = ImageOps.autocontrast(im, cutoff=1)
    im = ImageEnhance.Contrast(im.convert("RGB")).enhance(1.15)
    sc = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * sc) + 1, round(im.height * sc) + 1), Image.LANCZOS)
    fx, fy = focus
    x0 = min(max(0, int(fx * im.width - W / 2)), im.width - W); y0 = min(max(0, int(fy * im.height - H / 2)), im.height - H)
    im = im.crop((x0, y0, x0 + W, y0 + H)); im = ImageEnhance.Brightness(im).enhance(bright)
    v = Image.new("L", (W, H), 0); d = ImageDraw.Draw(v)
    d.ellipse((-W * 0.3, -H * 0.15, W * 1.3, H * 1.15), fill=255); v = v.filter(ImageFilter.GaussianBlur(220))
    return Image.composite(im, ImageEnhance.Brightness(im).enhance(0.35), v)

def lab(c, text, cy, fill=YELLOW):
    block(c, text, fnt(SANS_B, 36), cy, width=900, fill=fill, scrim=0.25, stroke=3)

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); od = sys.argv[2]; os.makedirs(od, exist_ok=True)
    n = len(spec["slides"])
    for i, s in enumerate(spec["slides"], 1):
        c = (bw_bg if spec.get("bw") else warm_bg)(s["img"], s.get("focus", (0.5, 0.5)), s.get("bright", 0.92 if not spec.get("bw") else 0.85))
        if s["kind"] == "hook":
            t = s["text"].upper(); top, bot = block(c, t, fitfont(c, t, BLACK, 100, 880, 5), s.get("tk_cy", s.get("cy", 900)), width=880, scrim=0.42)
            if s.get("label"): lab(c, s["label"], top - 110)
            if s.get("sub"): block(c, s["sub"], fnt(SANS_B, 46), bot + 120, width=800, fill=YELLOW, scrim=0.3, stroke=3)
        elif s["kind"] == "verse":
            ft = fitfont(c, s["text"], SERIF_I, 84, 840, 8); top, bot = block(c, s["text"], ft, s.get("tk_cy", s.get("cy", 900)), width=840, scrim=0.5)
            block(c, s["ref"], fnt(SANS_B, 84 if len(s["ref"]) <= 15 else 70), top - 120, fill=YELLOW, scrim=0, stroke=6)
            if s.get("label"): lab(c, s["label"], max(300, top - 230))
            if s.get("n"): lab(c, s["n"], max(300, top - 210), (255, 255, 255))
            if s.get("note"): block(c, s["note"], fnt(SANS_B, 46), bot + 140, width=780, fill=(255, 255, 255), scrim=0.4, gap=1.18)
        elif s["kind"] == "hope":
            ft = fitfont(c, s["text"], SERIF_B, 92, 860, 7); top, bot = block(c, s["text"], ft, s.get("cy", 930), width=860, scrim=0.45, gap=1.12)
            lab(c, s.get("label", "HERE'S THE HOPE"), top - 110)
        elif s["kind"] == "cta":
            t = (s.get("text") or spec.get("ig_cta", "")).upper(); top, bot = block(c, t, fitfont(c, t, BLACK, 88, 880, 5), s.get("tk_cy", s.get("cy", 800)), width=880, scrim=0.42)
            if s.get("amen"):
                t2, b2 = block(c, s["amen"], fnt(SANS_B, 52), bot + 150, width=760, fill=YELLOW, scrim=0.3, stroke=3)
            else: b2 = bot + 40
            block(c, "Follow for a verse every day", fnt(SANS, 42), b2 + 110, scrim=0)
        block(c, "@GODNOFILTER", fnt(SANS_B, 30), 215, fill=(255, 255, 255), scrim=0, stroke=2)
        fn = f"{od}/{spec['id']}_{i:02d}.png"; c.save(fn, optimize=True); print(fn)
