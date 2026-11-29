---
name: session-clipper
description: Turns a recorded Peak Circle / Peak Room session (screen recordings of the theater with the camera tiles) into one HERO video and 5–6 SHORTS with a strong hook and one strong line each, so people who missed it think «كان لازم أكون هناك» or «هتعلم حاجة جديدة» and book the next one. Use for "make the story from the session", "clips from Circle #N", "hero video", "recap", "highlights", "cut the session", or any session recording in ~/Downloads/peak-circle-*.mp4. Covers purpose → ingest every recording → who's who → mine every moment → coverage map → plan → cut → build → QA gate → hand over. Owned by the session-clipper agent.
---

# Session clipper: hero + shorts from a session recording

Built 5 Nov 2026 from Peak Circle #1 (Tarek's notes over ~12 versions). Every rule below cost a round trip. Read it all.

## Run it on your Mac (anyone with the recording)
Everything this skill needs ships inside it, in `kit/`:
| Path | What |
|---|---|
| `kit/tools/` | `ingest.py` `tiles.py` `reactions.py` `cutcheck.py` `tile_track.py` `qa.py` (wherever this file says `tools/session/…`) + `heavy.py` (one heavy job at a time) + `circle_outro_cutout.sh` |
| `kit/studio/` | the Remotion project: `src/index-circle-yap.tsx` = the **yapping shorts** (current look), `src/index-circle-outro.tsx` = the **Circle outro** (`circle-outro-general` = the general end card), fonts, music, Peak symbol |
| `kit/outro/PeakCircle-outro-general-v1.mp4` | the finished general outro, ready to append to any short |

**One-time setup** (ask Claude to do it): `brew install ffmpeg whisper-cpp node`, download the whisper model `ggml-large-v3-turbo.bin`, then `pip3 install numpy scipy pillow`. If whisper is not in `~/.voicemode/services/whisper/`, set `WHISPER_CLI` (path to `whisper-cli`) and `WHISPER_MODEL` (path to the model). Copy `kit/studio` to a working folder (e.g. `~/Circle-studio`) and run `npm install` there once.

**Per Circle:** put the recordings in `~/Downloads/peak-circle-<N>/`, run step 1 (ingest) with `python3 <kit>/tools/heavy.py python3 <kit>/tools/ingest.py …`, follow the process below, put the cut clips in `studio/public/circle<N>-yap/`, add the shorts to `YAPS` in `studio/src/circle/CircleYap.tsx` (copy an existing entry), render with `npx remotion render src/index-circle-yap.tsx <id> out/<id>.mp4 --crf=16`.

**Current look = the yapping shorts** (Circle #4, 26 Nov): 3–4 shorts of 40–60 s, face fills the frame, no hero video. The older looks below (card, theater-on-top) are history unless Tarek asks for them. Adobe Podcast voice cleanup is done by hand on podcast.adobe.com (Speech 80), then placed back on the cut.

## 0 · The purpose (write it before touching footage)
One line, agreed with Tarek: **someone who wasn't there finishes the video thinking «كان لازم أكون هناك» or «هتعلم حاجة جديدة», and books the next session** (Circle #2 target: 50 people).
- The video is about the **people and what happened**, never a product pitch. A beat like «تطلع على الـ stage وتتكلم» over the app's UI reads as selling Peak and was rejected.
- Three lanes make the FOMO: **learn** (real insights said in the room), **who's there** (names + what they do), **moments** (laughs, the room clapping, real reactions).
- It never closes. No goodbye («باي باي والسلام» was cut). End open: the next date, time in **Dubai time**, and "you're next".

## 1 · The deliverables
| Piece | Length | Shape |
|---|---|---|
| **Hero** | 30–60 s, 9:16 | hook in the first 3 s (strongest reaction or insight on a real face) → thank-you beat → 3–5 lines across the three lanes → a real room moment → end card |
| **Shorts ×5–6** | 15–45 s each | one speaker, one idea: hook text on screen in the first 2 s, the line itself (whole sentences), name + what they do, closing card "Peak Circle · every Wednesday 8 PM Dubai" |
| Story 2 | still | Thu–Fri after the session: open question "what should we talk about?" (no promise they choose). Topic announced Sunday, posts on it Sun–Wed. No poll on the Circle day (Tarek, 6 Nov) |

## 2 · House rules (all from Tarek, all hard)
**Faces**
- Real faces only. Each line shows the speaker's own camera, cut tight from their tile. Never the voxel avatar, never the app chrome around it.
- If a speaker's camera is off in one recording, look in the session's other recordings first (the guest was off in 18:22, on in 18:13).
- **Art director call:** footage that doesn't fit (dark, driving at night, half-face) does not go in. Say so, show a frame, offer "over the room shot" or "leave out", and let Tarek decide (The Hook was left out on #1).
- A line with weak value or bad light: drop it even if the person is important (a guest's FOMO line was dropped; she stays on the faces wall with her well-lit frames).

**Cuts**
- **Never cut inside a sentence.** Cut dead air only between sentences. the guest's «Honestly, I am… I'm shocked» stays whole.
- **Never freeze a frame** to pad or to hide a glitch. It reads as buffering. No end holds either.
- Every cut sits on a pause (`cutcheck.py`) and is re-transcribed. A neighbour's word at the edge is a fail ("sorry" before «أنا» only showed up in English mode).
- Tiles slide when the speaker changes. Start a clip only after the tile has settled (measure per frame). Otherwise open on the wide room shot and cut to the close-up once the tile is full size, or track it (`tile_track.py`).
- Who speaks = the "X is speaking" chip initials + whose lips move. Never guess by voice (TO = another guest, not Tarek Jamal).

**Look (Circle #1 approved theme, «تحفه»)**
- Dark night background, the speaker's face blurred huge behind a rounded card, gold topic tag on the card's top edge, Cairo captions (his video font) word by word with gold key words, a centred frosted name bar flush on the card's bottom edge (name, then what they do), a light warm grade on every camera.
- **Keep the approved theme on a rework.** Change the story inside it. A full restyle (cream polaroid "warm" cut) was rejected and deleted: «مفيهوش حاجة عدلة». If a new look really seems needed, send 1–2 style frames first.
- No "Founding Member" badges. Name tags say what the person actually does (public LinkedIn/site, double-checked), and Tarek's word wins (a guest = Team, their company).
- Mixed Arabic/English captions: keep each Latin run in one LTR nowrap block (inline-blocks reverse otherwise).
- Hide the app's own "X · speaking" label (the name bar covers it from frame 0) and the mouse cursor.

**Sound**
- Whole sentences, original voice, 30–40 ms fades at every cut. Music ducked under speech (~0.1), up on cards and room moments (~0.3–0.45).
- Longer than one music track: an opening track crossfades into the main one, timed to end on the last frame. Never let the music stop before the end card.
- Final loudness -15 LUFS, peak ≤ -1 dBFS.

## 3 · Process
0. **Brief (one line to Tarek):** purpose, audience, the next date and the goal number, the deliverables.
1. **Ingest every recording** (a session is often split: 17:26, 18:03, 18:13, 18:22 on #1):
   `python3 tools/heavy.py python3 tools/session/ingest.py <work> ~/Downloads/peak-circle-*-<date>-*.mp4`
   Read every `<rec>.lines.txt` top to bottom. Not skimming: the best lines on #1 were deep in the hour.
2. **Who's who:** `tiles.py REC --sheet 0 <dur> 1/30 sheet.jpg` per recording → map each person's camera on/off and good/bad light per stretch. Chips give initials. Look up roles (LinkedIn / own site). Write `people.json` (name, chip, role, recordings, light).
3. **Mine every moment** into `moments.md`, one row each: rec, start–end, speaker, the exact words, lane (learn / who / moment / FOMO / hook), face quality (lit? camera on? settled?), and a score:
   - hook power 0–3 (surprise, contrarian, a number, a story with a twist)
   - stands alone 0–3 (makes sense with no context)
   - face 0–2 (lit, frontal, settled tile)
   - energy 0–2 (laugh, gesture, emotion)
   - Also run `reactions.py` on each recording for the room's claps/hearts (the "The room is clapping" toast is gold).
4. **Coverage map:** the session's main topics and questions (from the transcript). The hero must touch the best one of each lane, and the shorts must cover the top insights between them. Nothing important left unlooked.
5. **Plan (send before rendering):** hero storyboard (order, each line in words, why it's there), the 5–6 shorts (hook text + the line + timestamps + score), and what you dropped and why (art-director calls). One page.
6. **Cut:** `tiles.py` for the rect at the clip's start AND end. `cutcheck.py` both edges. Crop 208x156 inside the border → 1040x780 (lanczos, hqdn3d 2:2:3:3, cas 0.6). Glides: wide room crop (760x570 at 450,70) or `tile_track.py`. Clips go in `chatter-motion/public/circle<N>/face/`.
7. **Build:** `chatter-motion/src/circle/CircleFaces.tsx` is the template (LIB of clips with word timings, VARIANTS, Speech / Thanks / Outro, `joins` for between-sentence cuts, `footerFrom` for wide shots). Word timings come from whisper `-ml 1 -sow` on the clip, checked against the energy curve.
8. **QA gate (every render, before Tarek):** `python3 tools/heavy.py python3 tools/session/qa.py out.mp4 sheet.jpg`. Then look at the sheet (labels, faces cut, caption side, empty frames) and read both transcripts (every sentence whole, no stray words). Fix, re-run.
9. **Hand over:** the file(s), lengths, loudness, what you checked, what you could NOT check (you can't hear it: name what he should listen for), the one decision you need.
10. **Learn:** every correction goes into this file or `~/dev/routines/session-clipper/DECISIONS.md` the same day.

## 4 · Heavy jobs
One heavy job at a time on Tarek's Mac: every whisper / ffmpeg encode / Remotion render goes through `python3 tools/heavy.py …` (file-lock queue). Remotion concurrency is capped in remotion.config.ts.

## 5 · Tools (chatter-motion/tools/session/)
| Tool | Does |
|---|---|
| `ingest.py` | every recording → wav + word srt + readable `lines.txt` with absolute seconds |
| `tiles.py` | tile rects at time T (speaking border + all tiles), or a camera-row contact sheet over time |
| `reactions.py` | the room's emoji reaction bursts (claps etc.) |
| `cutcheck.py` | energy at both cut edges + nearest pause + transcript in ar and en |
| `tile_track.py` | follows a sliding tile frame by frame and crops it (right-anchored) |
| `qa.py` | the gate: length, loudness, black/freeze scan, 1 fps sheet, full transcript ar + en |


## 7 · No upscale (5 Nov, Tarek rejected it)
An AI upscale of faces (Real-ESRGAN general at a 60–85% mix, `tools/session/upscale.py`) was tried and **rejected**: «مش حلو… خليها على طبيعتها». Ship natural footage (lanczos + hqdn3d + cas only). The fix for soft faces is upstream: record the session with bigger camera tiles (full screen / Cinema view) or each camera track.

## 7 · Shorts (approved look, 5 Nov)
- One frame, 9:16: **theater on top** (crop 820x533 at 420,148: camera row + hall + sign, labels blurred, chip cropped out) and **the speaker's own tile below** (natural crop only: Tarek rejected AI upscale «خليها على طبيعتها»). Comp: `src/circle/CircleShorts.tsx`.
- Source clips: one decode, both crops per frame, the big tile tracked by its right border (rows y 160–216, above the small tiles), app labels blurred, audio from the recording's own 48 kHz track. If the app makes another person's tile big mid-line, show the camera row in the card for those seconds (`wide`), never the wrong face.
- Hook ~2 s on the theater → drops into the gold tag; captions one short line at a time (≤ ~22 chars), nowrap; unclear words get no caption (`BLANK`) rather than a guess; 2.5 s end card that keeps moving (no static hold).
- Length 15–45 s including the end card. Cut only on measured pauses (`gaps`/energy), re-transcribe each built clip in ar and en.
