"""Instagram/Facebook 4:5 carousel (1080x1350) from a hope spec. Run with CAR_H=1350.
usage: CAR_H=1350 python3 car/car_ig.py <spec.json> <outdir>"""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from car_common import *
from car_hope import warm_bg, bw_bg, lab
assert H == 1350
if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); od = sys.argv[2]; os.makedirs(od, exist_ok=True)
    for i, s in enumerate(spec["slides"], 1):
        c = (bw_bg if spec.get("bw") else warm_bg)(s["img"], s.get("focus", (0.5, 0.5)), s.get("bright", 0.85 if spec.get("bw") else 0.92))
        k = s["kind"]
        if k == "hook":
            t = s["text"].upper(); top, bot = block(c, t, fitfont(c, t, BLACK, 92, 880, 5), s.get("cy", 660), width=880, scrim=s.get("scrim", 0.42))
            if s.get("swipe", "SWIPE FOR HOPE"): lab(c, s.get("swipe", "SWIPE FOR HOPE"), bot + 110, (255, 255, 255))
        elif k == "verse":
            ft = fitfont(c, s["text"], SERIF_I, 74, 860, 7); top, bot = block(c, s["text"], ft, 680, width=860, scrim=0.5)
            block(c, s["ref"], fnt(SANS_B, 72 if len(s["ref"]) <= 15 else 60), top - 100, fill=YELLOW, scrim=0, stroke=5)
            if s.get("note"): block(c, s["note"], fnt(SANS_B, 42), bot + 105, width=800, scrim=0.4, gap=1.18)
        elif k == "hope":
            ft = fitfont(c, s["text"], SERIF_B, 84, 860, 6); top, bot = block(c, s["text"], ft, 690, width=860, scrim=0.45, gap=1.12)
            lab(c, s.get("label", "HERE'S THE HOPE"), top - 100)
        elif k == "cta":
            # Meta demotes comment/share bait (e.g. "Type Amen", "Send this to"), so IG/FB closes on a line, not an ask.
            t = s.get("ig_cta") or spec.get("ig_cta") or "He's not finished with your story."
            top, bot = block(c, t.upper(), fitfont(c, t.upper(), BLACK, 78, 880, 5), s.get("cy", 620), width=880, scrim=0.42)
            block(c, "A verse every day · @godnofilter", fnt(SANS_B, 36), bot + 110, fill=YELLOW, scrim=0.25, stroke=3)
        block(c, "@GODNOFILTER", fnt(SANS_B, 28), 1280, fill=(255, 255, 255), scrim=0, stroke=2)
        fn = f"{od}/{spec['id']}_ig{i:02d}{spec.get('ver','')}.jpg"; c.convert("RGB").save(fn, quality=92); print(fn)
