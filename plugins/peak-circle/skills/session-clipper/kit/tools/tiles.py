#!/usr/bin/env python3
"""Where is each camera tile at time T in a Peak Circle recording (1670x1080 screen capture)?

  python3 tools/session/tiles.py REC.mp4 T [T2 ...]          -> speaking tile (blue border) + every tile blob, per time
  python3 tools/session/tiles.py REC.mp4 --sheet START DUR FPS OUT.jpg   -> contact sheet of the camera row (who is on, who speaks)

Crop rule that worked on #1: the big tile's inner picture = border box inset 4 px, 208x156 (4:3).
Known big-tile slots (right edge 1075/1141 etc.) move when people join, so measure every clip, at its start AND end.
The "X is speaking" chip above the row names the speaker by initials (e.g. TO = another guest); check it, never guess a voice.
"""
import subprocess, sys, numpy as np

rec = sys.argv[1]
W, H = 1670, 1080

def frame(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", rec, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(int)

if sys.argv[2] == "--sheet":
    start, dur, fps, out = sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6]
    n = max(1, round(float(dur) * float(fps)))
    cols = 4 if n > 8 else n
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", start, "-t", dur, "-i", rec, "-vf",
                    f"fps={fps},crop=900:260:380:90,scale=450:-2,tile={cols}x{(n + cols - 1) // cols}", "-frames:v", "1", out], check=True)
    print(out); sys.exit()

from scipy import ndimage
for t in sys.argv[2:]:
    im = frame(float(t))
    blue = (im[:, :, 2] > 150) & (im[:, :, 2] - im[:, :, 0] > 60)
    sub = blue[100:360, 450:1250]
    cols = np.where(sub.sum(0) > 60)[0]; rows = np.where(sub.sum(1) > 60)[0]
    speak = None
    if len(cols) and len(rows):
        x0, x1, y0, y1 = cols.min() + 450, cols.max() + 450, rows.min() + 100, rows.max() + 100
        speak = f"border x {x0}-{x1} y {y0}-{y1}  -> crop 208:156:{x0 + 4}:{y0 + 4} (check width ~217 = one tile)"
    reg = im[90:420, 250:1450].mean(2) > 38
    lab, _ = ndimage.label(ndimage.binary_opening(reg, iterations=2))
    blobs = sorted((s[1].start + 250, s[0].start + 90, s[1].stop - s[1].start, s[0].stop - s[0].start) for s in ndimage.find_objects(lab)
                   if s[1].stop - s[1].start > 80 and s[0].stop - s[0].start > 60)
    print(f"t={t}: speaking {speak or 'none (no blue border)'}\n   tiles (x,y,w,h): {blobs}")
