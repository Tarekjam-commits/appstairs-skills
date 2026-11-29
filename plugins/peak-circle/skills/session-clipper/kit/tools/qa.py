#!/usr/bin/env python3
"""The gate before Tarek sees any session cut.

  python3 tools/heavy.py python3 tools/session/qa.py OUT.mp4 SHEET.jpg

Prints length, size, loudness (target -15 LUFS, peak <= -1 dBFS), every black frame and every freeze >= 0.35 s,
writes a 1-frame-per-second contact sheet, and transcribes the whole file in Arabic and English.
Then YOU look at the sheet (labels showing? faces cut? captions wrong side?) and read both transcripts
(every sentence whole? a stray word at a clip edge?). A freeze is only OK on the final end-card hold.
"""
import pathlib, re, subprocess, sys

f, sheet = sys.argv[1], sys.argv[2]
run = lambda *c: subprocess.run(c, capture_output=True, text=True)
dur = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f).stdout)
wh = run("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", f).stdout.strip()
loud = run("ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-").stderr
I = re.findall(r"I:\s+(-?[\d.]+) LUFS", loud)[-1]; pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", loud)[-1]
scan = run("ffmpeg", "-hide_banner", "-i", f, "-vf", "blackdetect=d=0.1:pix_th=0.08,freezedetect=n=0.002:d=0.35", "-an", "-f", "null", "-").stderr
print(f"{f}\n  {dur:.2f} s, {wh}, {I} LUFS, peak {pk} dBFS")
print("  black:", re.findall(r"black_start:([\d.]+)", scan) or "none")
print("  freezes:", re.findall(r"freeze_start: ([\d.]+)", scan) or "none")
cols = 10
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", f"fps=1,scale=160:-2,tile={cols}x{int(dur) // cols + 1}", "-frames:v", "1", sheet], check=True)
print("  sheet:", sheet)
wav = pathlib.Path("/tmp/qa.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ar", "16000", "-ac", "1", str(wav)], check=True)
WB = pathlib.Path(__import__("os").environ.get("WHISPER_CLI", str(pathlib.Path.home() / ".voicemode/services/whisper/build/bin/whisper-cli")))
M = pathlib.Path(__import__("os").environ.get("WHISPER_MODEL", str(pathlib.Path.home() / ".voicemode/services/whisper/models/ggml-large-v3-turbo.bin")))
for lang in ("ar", "en"):
    out = run(str(WB), "-m", str(M), "-f", str(wav), "-l", lang, "-mc", "0").stdout
    print(f"\n  [{lang}]\n" + "\n".join("  " + l for l in out.splitlines() if l.startswith("[")))
