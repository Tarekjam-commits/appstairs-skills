#!/usr/bin/env python3
"""Check a cut before using it: is it on a pause, and does it hold the WHOLE sentence and nothing else?

  python3 tools/heavy.py python3 tools/session/cutcheck.py REC.wav START END [--lang ar|en|auto]

Prints the energy (10 ms) around START and END, the nearest quiet spots, then transcribes START..END.
Rules from Circle #1: start on a quiet spot just before the first word; end just after the last word, before the next one.
Never cut inside a sentence. Watch for a neighbour's word at the edges: Arabic mode silently drops English words
("sorry" at a clip start was only caught with --lang en), so check both languages when English is near the edge.
"""
import subprocess, sys, wave, pathlib, numpy as np

wav, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
langs = [sys.argv[sys.argv.index("--lang") + 1]] if "--lang" in sys.argv else ["ar", "en"]
w = wave.open(wav); sr = w.getframerate()

def energy(t0, t1):
    w.setpos(int(t0 * sr)); y = np.frombuffer(w.readframes(int((t1 - t0) * sr)), np.int16) / 32768; h = sr // 100
    return [(t0 + i / 100, float(np.sqrt((y[i * h:(i + 1) * h] ** 2).mean()))) for i in range(len(y) // h)]

for label, t in (("START", a), ("END", b)):
    e = energy(max(0, t - 0.5), t + 0.5)
    # rooms are noisy: "quiet" = clearly below this window's speech level, not absolute silence
    thr = max(0.012, 0.3 * float(np.percentile([v for _, v in e], 60)))
    quiet = [x for x, v in e if v < thr]
    near = min(quiet, key=lambda x: abs(x - t)) if quiet else None
    dip = min((p for p in e if abs(p[0] - t) <= 0.3), key=lambda p: p[1])
    print(f"{label} {t:.2f}: energy x1000 " + " ".join(f"{x:.2f}:{int(v * 1000)}" for x, v in e[::2]))
    print(f"   nearest quiet (<{thr * 1000:.0f}): {near:.2f}" if near is not None else "   NO quiet spot within 0.5 s (cut would clip a word)")
    print(f"   deepest dip within 0.3 s: {dip[0]:.2f} ({dip[1] * 1000:.0f})")

tmp = pathlib.Path("/tmp/cutcheck.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", wav, "-ar", "16000", "-ac", "1", str(tmp)], check=True)
WB = pathlib.Path(__import__("os").environ.get("WHISPER_CLI", str(pathlib.Path.home() / ".voicemode/services/whisper/build/bin/whisper-cli")))
M = pathlib.Path(__import__("os").environ.get("WHISPER_MODEL", str(pathlib.Path.home() / ".voicemode/services/whisper/models/ggml-large-v3-turbo.bin")))
for lang in langs:
    out = subprocess.run([str(WB), "-m", str(M), "-f", str(tmp), "-l", lang, "-mc", "0", "-nt"], capture_output=True, text=True).stdout
    print(f"[{lang}] {' '.join(out.split())}")
