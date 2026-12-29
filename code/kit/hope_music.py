"""Hopeful felt-piano bed for carousel videos (major key, warm, no hits).
usage: python3 hope_music.py <out.wav> <seconds> [seed] [key_shift]
D major, I-V-vi-IV then IV-I-V-I, 3.2 s per chord (75 bpm), soft arpeggio + rising melody + warm pad.
"""
import sys, subprocess, numpy as np, soundfile as sf
out, dur = sys.argv[1], float(sys.argv[2])
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
ks = int(sys.argv[4]) if len(sys.argv) > 4 else 0
sr = 44100; n = int(dur * sr); t = np.arange(n) / sr
rng = np.random.default_rng(seed)
note = lambda m: 440 * 2 ** ((m + ks - 69) / 12)
def tone(f, d, vel, decay=2.4):
    m = int(d * sr); tt = np.arange(m) / sr
    env = np.exp(-tt / decay) * np.minimum(1, tt / 0.012)
    w = sum(a * np.sin(2 * np.pi * f * k * tt + rng.uniform(0, 1)) * np.exp(-tt * (k - 1) * 1.6)
            for k, a in ((1, 1), (2, .30), (3, .09), (4, .03)))
    return (w * env * vel).astype(np.float32)
def put(buf, x, ts):
    i = int(ts * sr)
    if i < 0: x = x[-i:]; i = 0
    if i >= len(buf) or len(x) == 0: return
    m = min(len(x), len(buf) - i); buf[i:i + m] += x[:m]
# bass, then chord tones (MIDI). D=50
PROG = [[38, 50, 54, 57], [37, 49, 52, 57], [35, 47, 50, 54], [43, 50, 55, 59],   # D  A/C#  Bm  G
        [43, 50, 55, 59], [38, 50, 54, 57], [45, 49, 52, 57], [38, 50, 54, 57]]   # G  D  A  D
MEL = [[74, 76, 78], [76, 73], [74, 71, 74], [79, 78, 76],
       [74, 76, 79], [78, 76, 74], [76, 78, 76], [74]]
CH = 3.2; BEAT = 0.8
pn = np.zeros(n, np.float32)
for ci in range(int(dur / CH) + 1):
    ch = PROG[ci % 8]; t0 = ci * CH
    put(pn, tone(note(ch[0]), 4.5, .42, 3.2), t0)
    for k, idx in enumerate([1, 2, 3, 2, 1, 3, 2, 3]):
        put(pn, tone(note(ch[idx] + 12), 2.2, .12 + .04 * rng.random(), 1.9), t0 + k * BEAT / 2 + rng.uniform(-.01, .01))
    if ci >= 1:
        mel = MEL[ci % 8]; step = CH / max(len(mel), 2) if len(mel) > 1 else CH
        for j, m in enumerate(mel):
            put(pn, tone(note(m + 12 if ci % 16 >= 8 else m), 2.8, .20, 2.4), t0 + 0.05 + j * min(step, 1.2))
pn /= np.abs(pn).max() + 1e-9
pad = np.zeros(n, np.float32)
for ci in range(int(dur / CH) + 1):
    ch = PROG[ci % 8]; s = ci * CH
    env = np.clip((t - s) / 0.9, 0, 1) * np.clip((s + CH + 0.8 - t) / 0.9, 0, 1)
    for m in ch[1:]:
        f = note(m)
        pad += (0.035 * env * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t))).astype(np.float32)
mix = pn * 0.85 + pad * 0.45
mix *= np.clip(t / 0.6, 0, 1) * np.clip((dur - t) / 1.5, 0, 1)
mix /= np.abs(mix).max() + 1e-9
sf.write(out + ".dry.wav", mix * 0.8, sr)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out + ".dry.wav", "-af",
                "aecho=0.8:0.55:60|130|240:0.28|0.20|0.10,lowpass=f=7000,loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", "48000", out], check=True)
print("music ok", out)
