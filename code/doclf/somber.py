"""Somber felt-piano bed + low hits for kinetic shorts.
usage: python3 somber.py <out.wav> <seconds> [hit_t1,hit_t2,...] [seed]
A-minor progression (Am F C G), 4 s per chord, soft arpeggio + sparse melody, reverb via ffmpeg.
"""
import sys, subprocess, numpy as np, soundfile as sf
out, dur = sys.argv[1], float(sys.argv[2])
hits = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 3
sr = 44100; n = int(dur * sr); t = np.arange(n) / sr
rng = np.random.default_rng(seed)
note = lambda m: 440 * 2 ** ((m - 69) / 12)
def tone(f, d, vel, decay=2.2):
    m = int(d * sr); tt = np.arange(m) / sr
    env = np.exp(-tt / decay) * np.minimum(1, tt / 0.008)
    w = sum(a * np.sin(2 * np.pi * f * k * tt + rng.uniform(0, 1)) * np.exp(-tt * (k - 1) * 1.1) for k, a in ((1, 1), (2, .38), (3, .14), (4, .06)))
    return (w * env * vel).astype(np.float32)
def put(buf, x, ts):
    i = int(ts * sr)
    if i < 0: x = x[-i:]; i = 0
    if i >= len(buf) or len(x) == 0: return
    m = min(len(x), len(buf) - i); buf[i:i + m] += x[:m]
PROG = [[45, 57, 60, 64], [41, 53, 57, 60], [36, 52, 55, 60], [43, 55, 59, 62]]
MEL = [76, 74, 72, 71, 72, 69, 67, 69]
pn = np.zeros(n, np.float32)
CH = 4.0
for ci in range(int(dur / CH) + 1):
    ch = PROG[ci % 4]; t0 = ci * CH
    put(pn, tone(note(ch[0] - 12), 5, .5, 3.0), t0)
    put(pn, tone(note(ch[0]), 5, .25, 3.0), t0)
    for k, idx in enumerate([1, 2, 3, 2, 1, 2, 3, 2]):
        put(pn, tone(note(ch[idx] + 12), 2.5, .18 + .05 * rng.random()), t0 + k * 0.5 + rng.uniform(-.015, .015))
    if ci % 2 == 1:
        put(pn, tone(note(MEL[ci % len(MEL)]), 3.5, .22, 2.6), t0 + 1.0)
pn /= np.abs(pn).max() + 1e-9
# warm pad underneath (each chord computed only over its own window: same sound, much faster)
pad = np.zeros(n, np.float32)
for ci in range(int(dur / CH) + 1):
    ch = PROG[ci % 4]; s = ci * CH
    a, b = int(s * sr), min(n, int((s + CH + 1.0) * sr) + 1); tt = t[a:b]
    if not len(tt): continue
    env = np.clip((tt - s) / 1.2, 0, 1) * np.clip((s + CH + 1.0 - tt) / 1.2, 0, 1)
    for m in ch[1:]:
        pad[a:b] += (0.05 * env * np.sin(2 * np.pi * note(m) * tt)).astype(np.float32)
mix = pn * 0.8 + pad * 0.5
# low hits (pattern interrupt on the hook / verse)
for h in hits:
    m = int(1.6 * sr); tt = np.arange(m) / sr
    boom = (np.sin(2 * np.pi * (48 - 10 * tt) * tt) * np.exp(-tt / 0.45) * 0.9).astype(np.float32)
    put(mix, boom, h)
mix *= np.clip(t / 0.05, 0, 1) * np.clip((dur - t) / 1.2, 0, 1)
mix /= np.abs(mix).max() + 1e-9
sf.write(out + ".dry.wav", mix * 0.8, sr)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out + ".dry.wav", "-af",
                "aecho=0.8:0.6:70|140|260:0.30|0.22|0.12,loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", out], check=True)
print("music ok", out)
