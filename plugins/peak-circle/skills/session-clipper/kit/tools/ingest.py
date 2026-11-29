#!/usr/bin/env python3
"""Ingest a Peak Circle / Peak Room session: every recording -> 16 kHz wav -> full word-level transcript.

  python3 tools/heavy.py python3 tools/session/ingest.py WORKDIR REC1.mp4 [REC2.mp4 ...] [--lang ar]

Writes per recording, in WORKDIR:
  <name>.wav            16 kHz mono, the timing source for every cut
  <name>.words.srt      one word per cue (whisper -ml 1 -sow)
  <name>.lines.txt      phrases with ABSOLUTE seconds: "  123.45  the words…"  (read this one top to bottom)
Gotchas baked in: -mc 0 (no repetition loops), turbo model. Arabic mode transliterates or drops English words:
re-check every English quote with cutcheck.py --lang en before captioning it.
"""
import pathlib, re, subprocess, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
lang = sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else "ar"
if "--lang" in sys.argv: args.remove(lang)
work = pathlib.Path(args[0]); work.mkdir(parents=True, exist_ok=True)
WB = pathlib.Path(__import__("os").environ.get("WHISPER_CLI", str(pathlib.Path.home() / ".voicemode/services/whisper/build/bin/whisper-cli")))
MODEL = pathlib.Path(__import__("os").environ.get("WHISPER_MODEL", str(pathlib.Path.home() / ".voicemode/services/whisper/models/ggml-large-v3-turbo.bin")))

def ts(x):
    h, m, r = x.split(":"); s, ms = r.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000

for rec in args[1:]:
    name = pathlib.Path(rec).stem
    wav, base = work / f"{name}.wav", work / f"{name}.words"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", rec],
                               capture_output=True, text=True).stdout or 0)
    print(f"== {name}  {dur / 60:.1f} min", flush=True)
    if not wav.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", rec, "-ar", "16000", "-ac", "1", str(wav)], check=True)
    if not pathlib.Path(f"{base}.srt").exists():
        subprocess.run([str(WB), "-m", str(MODEL), "-f", str(wav), "-l", lang, "-mc", "0", "-ml", "1", "-sow", "-osrt", "-of", str(base)],
                       check=True, capture_output=True)
    words = [(ts(a), ts(e), w.strip()) for a, e, w in re.findall(r"(\S+) --> (\S+)\n(.*)", pathlib.Path(f"{base}.srt").read_text())
             if w.strip()]
    lines, cur, start, last = [], [], None, 0
    for a, e, w in words:
        if cur and (a - last > 0.7 or len(cur) >= 14):
            lines.append(f"{start:9.2f}  {' '.join(cur)}"); cur, start = [], None
        if start is None: start = a
        cur.append(w); last = e
    if cur: lines.append(f"{start:9.2f}  {' '.join(cur)}")
    (work / f"{name}.lines.txt").write_text("\n".join(lines))
    print(f"   {len(words)} words, {len(lines)} lines -> {work / (name + '.lines.txt')}")
