"""Slides -> TikTok video with slow push-in, crossfades and our own hopeful piano.
usage: python3 hope_video.py <spec.json> <slides_dir> <out.mp4> [seed]
Durations: hook 3.5 s, verse 2.6 s + 0.30 s/word (5-10 s), hope 5 s, cta 4.5 s, single 9 s."""
import json, sys, subprocess, os, glob
spec = json.load(open(sys.argv[1])); sd = sys.argv[2]; out = sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
here = os.path.dirname(os.path.abspath(__file__))
slides = spec.get("slides") or [{"kind": "single", "text": spec.get("text", "")}]
files = sorted(glob.glob(f"{sd}/{spec['id']}_*.png"))
assert len(files) == len(slides), (len(files), len(slides))
def dur(s):
    k = s["kind"]
    if k == "hook": return 3.0
    if k in ("verse", "single"):
        w = len(s["text"].split()) + len((s.get("note") or "").split())
        return min(8.0 if k == "verse" else 11.0, max(4.5 if k == "verse" else 8.0, 1.8 + 0.23 * w))
    if k == "hope": return 4.5
    return 4.5
X = 0.6; fps = 30
ds = [dur(s) for s in slides]
tmp = out + ".parts"; os.makedirs(tmp, exist_ok=True)
parts = []
for i, (f, d) in enumerate(zip(files, ds)):
    p = f"{tmp}/p{i}.mp4"; fr = int((d + X) * fps)
    z = f"zoompan=z='1+0.035*on/{fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps={fps}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", f, "-vf", f"scale=2160:-1,{z},format=yuv420p",
                    "-frames:v", str(fr), "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", p], check=True)
    parts.append(p)
total = sum(ds) + X
# chain xfades
inputs = sum([["-i", p] for p in parts], [])
fc, last, off = [], "[0:v]", 0.0
for i in range(1, len(parts)):
    off += ds[i - 1]
    lab = f"[v{i}]"; fc.append(f"{last}[{i}:v]xfade=transition=fade:duration={X}:offset={off - X * 0 :.3f}{lab}"); last = lab
music = f"{tmp}/music.wav"
if os.environ.get("MUSIC") == "somber":  # minor-key felt piano for somber/B&W posts
    subprocess.run(["python3", f"{here}/../somber.py", music, f"{total + 0.5:.2f}", "", str(seed)], check=True, capture_output=True)
else:
    subprocess.run(["python3", f"{here}/hope_music.py", music, f"{total + 0.5:.2f}", str(seed)], check=True, capture_output=True)
vf = ";".join(fc) if fc else "[0:v]copy[v0]"
vlast = last if fc else "[v0]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", music, "-filter_complex", vf,
                "-map", vlast, "-map", f"{len(parts)}:a", "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "medium",
                "-crf", "24", "-maxrate", "1500k", "-bufsize", "3000k", "-pix_fmt", "yuv420p", "-r", str(fps),
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
print("VIDEO OK", out, f"{total:.1f}s", os.path.getsize(out), "bytes")
