"""Minimal subset of pipeline/story60_lib.py needed by doc_short.py / doc_story.py (Nov 25, 2026 production run)."""
import sys, os, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
VERT = os.environ.get("VERT") == "1"
W, H, FPS, SS = (1080, 1920, 30, 2) if VERT else (1920, 1080, 30, 2)
BEATS = json.load(open(os.environ.get("BEATS", "dg/beats.json")))
DUR = BEATS[-1]["end"] + 1.6
FD = "fonts"
MONT = FD + "/fontsource-montserrat-5.3.0/package/files/montserrat-latin-{}-normal.woff"
CORM = FD + "/fontsource-cormorant-garamond-5.3.0/package/files/cormorant-garamond-latin-{}-{}.woff"
_F = {}
def F(p, s):
    if (p, s) not in _F: _F[(p, s)] = ImageFont.truetype(p, s)
    return _F[(p, s)]
GOLD, YEL, WHITE, INK, RED = (240, 200, 110), (250, 232, 70), (255, 255, 255), (60, 38, 22), (150, 30, 20)
K, K2 = (14, 9, 12), (44, 26, 34)
ease = lambda u: 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, u)))
clamp = lambda v, a=0, b=1: min(b, max(a, v))
rng = np.random.default_rng(5)
def bt(i): return BEATS[i]["t"]
def be(i): return BEATS[i]["end"]
def lerp(c0, c1, u): return tuple(a + (b - a) * u for a, b in zip(c0, c1))
