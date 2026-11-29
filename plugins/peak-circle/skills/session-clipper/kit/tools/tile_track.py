#!/usr/bin/env python3
"""Cut a speaker's camera tile out of a Peak Circle screen recording, following the tile frame by frame.

The app slides tiles around when the speaker changes; a fixed crop catches the slide (borders, neighbours).
This finds the speaking tile's blue border on every frame, anchored at its right edge, and crops inside it.

  python3 tools/session/tile_track.py SRC.mp4 START DUR RIGHT OUT.mp4 [--audio SRC.wav]
    RIGHT = x of the tile's right border once settled (e.g. 1075); the tile's bottom is always y 314.
"""
import subprocess, sys, numpy as np
from PIL import Image

src, start, dur, right, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
audio = sys.argv[sys.argv.index("--audio") + 1] if "--audio" in sys.argv else None
W, H, FPS, OW, OH = 1670, 1080, 30, 1040, 780
n = round(dur * FPS)

def rect(im, prev):
    blue = (im[:, :, 2] > 150) & (im[:, :, 2].astype(int) - im[:, :, 0] > 60)
    cols = blue[140:320, right - 420:right + 12].sum(0)
    hit = np.where(cols > 40)[0] + right - 420
    if not len(hit): return prev
    r = hit.max()
    lefts = hit[hit < r - 90]
    if not len(lefts): return prev
    l = lefts.max()  # the closest border left of the right edge = this tile's left border
    w = r - l - 8
    h = w * 0.75
    return (l + 4, 314 - 4 - h, w, h)

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-i", src, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       stdout=subprocess.PIPE)
enc_cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-"]
if audio:
    enc_cmd += ["-ss", str(start), "-t", str(dur), "-i", audio, "-af", f"afade=t=in:d=0.03,afade=t=out:st={dur - 0.06:.3f}:d=0.06",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
enc_cmd += ["-vf", "hqdn3d=2:2:3:3,cas=0.6,format=yuv420p", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-shortest", out]
enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
prev, log = None, []
for i in range(n):
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    im = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    prev = rect(im, prev)
    if prev is None: prev = (right - 214, 154, 208, 156)
    x, y, w, h = prev
    log.append((i, round(x), round(y), round(w)))
    enc.stdin.write(np.asarray(Image.fromarray(im).crop((round(x), round(y), round(x + w), round(y + h))).resize((OW, OH), Image.LANCZOS)).tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
moves = [r for k, r in enumerate(log) if k and r[1:] != log[k - 1][1:]]
print(out, "frames", len(log), "rect changes", len(moves), "first", log[0], "last", log[-1])
