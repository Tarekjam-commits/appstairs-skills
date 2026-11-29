#!/usr/bin/env python3
"""Find the room's emoji reactions (claps, hearts, fire) in a Peak Circle recording: the real "the room loved this" moments.

  python3 tools/heavy.py python3 tools/session/reactions.py REC.mp4 [TOP]

Counts warm emoji pixels (yellow/orange/red) over the theater hall, 2 fps, and prints the top bursts.
On #1 the room clapped at 1822 3519-3527 s: clap emojis over the avatars + the app's "The room is clapping" toast.
Always look at the frames before using a hit (a red REC dot or a slide can also be warm).
"""
import subprocess, sys, numpy as np

rec, top = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 15
W, H = 420, 270
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", rec, "-vf", f"fps=2,scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                     stdout=subprocess.PIPE)
hits = []
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    r = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(int)[80:250, 90:330]
    R, G, B = r[..., 0], r[..., 1], r[..., 2]
    hits.append(int((((R > 200) & (G > 140) & (B < 90)) | ((R > 200) & (G < 90) & (B < 90))).sum()))
hits = np.array(hits); base = np.median(hits)
order = np.argsort(hits)[::-1]
picked = []
for k in order:
    if hits[k] < base * 1.12: break
    if all(abs(k - j) > 6 for j in picked): picked.append(k)
    if len(picked) >= top: break
print(f"median {base:.0f} warm px; bursts (seconds, strength):")
for k in sorted(picked): print(f"  {k / 2:8.1f}  {hits[k]}  (x{hits[k] / max(base, 1):.2f})")
