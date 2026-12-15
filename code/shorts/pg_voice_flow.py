"""Smoother narration: one Kokoro call per section (not per sentence), beat times split by text length.
python3 pg_voice_flow.py <dir>  (env VOICE, SPEED, SEC_GAP) -> voice.wav + beats.json"""
import os, sys, re, json, numpy as np, soundfile as sf, subprocess, importlib.util
DIR = sys.argv[1]
spec = importlib.util.spec_from_file_location("dv", "doclf/doc_voice.py")
src = open(f"{DIR}/script.md", encoding="utf-8").read().split("## Opening", 1)[1]; src = "## Opening" + src
VOICE, SPEED, SEC_GAP = os.environ.get("VOICE", "af_heart"), float(os.environ.get("SPEED", 1.0)), float(os.environ.get("SEC_GAP", 0.45))
beats, sec, IMG = [], None, None
for l in src.splitlines():
    l = l.strip()
    if l.startswith("## "): sec = l[3:].strip(); continue
    if l.startswith("@"):
        p = l[1:].split(); fx, fy = (float(v) for v in p[1].split(",")) if len(p) > 1 else (0.5, 0.5)
        IMG = dict(key=p[0], focus=[fx, fy], ring=None, new=True); continue
    if not l or l.startswith("#"): continue
    m = re.match(r'^"(.*)" — (.+)$', l)
    beats.append(dict(sec=sec, raw=m.group(1) if m else l, ref=m.group(2).strip() if m else None, kind="verse" if m else "line"))
    beats[-1]["img"] = dict(IMG); IMG["new"] = False
def spoken(t):
    t = t.replace("LORD", "Lord").replace(" — ", ", ").replace("...", "").replace("…", "")
    t = re.sub(r"[\"“”]", "", t); return t.strip()
from kokoro_onnx import Kokoro
k = Kokoro("models/kokoro-v1.0.onnx", "models/voices-v1.0.bin")
SR = 24000; out, t = [], 0.0
secs = []
for b in beats:
    if not secs or secs[-1][0] != b["sec"]: secs.append((b["sec"], []))
    secs[-1][1].append(b)
for si, (name, bs) in enumerate(secs):
    if si: out.append(np.zeros(int(SR * SEC_GAP), np.float32)); t += SEC_GAP
    texts = [spoken(b["raw"]) for b in bs]
    a, sr = k.create(" ".join(texts), voice=VOICE, speed=SPEED, lang="en-us"); a = a.astype(np.float32)
    nz = np.where(np.abs(a) > 0.008)[0]
    a = a[max(0, nz[0] - 2400): min(len(a), nz[-1] + 4800)]
    f = int(SR * 0.012); a[:f] *= np.linspace(0, 1, f); a[-f*4:] *= np.linspace(1, 0, f*4)
    dur = len(a) / SR; L = [len(x) + 6 for x in texts]; tot = sum(L); c = 0
    for b, n in zip(bs, L):
        b["t"] = round(t + dur * c / tot, 3); c += n; b["end"] = round(t + dur * c / tot, 3)
    out.append(a); t += dur
    print(f"{name:10} {dur:5.2f}s {len(bs)} beats")
out.append(np.zeros(int(SR * 1.2), np.float32))
sf.write(f"{DIR}/voice_raw.wav", np.concatenate(out), SR)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{DIR}/voice_raw.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-ar", "44100", f"{DIR}/voice.wav"], check=True)
for b in beats: b["text"] = b.pop("raw")
json.dump(beats, open(f"{DIR}/beats.json", "w"), ensure_ascii=False, indent=1)
print("VOICE OK", round(t, 1), "s")
