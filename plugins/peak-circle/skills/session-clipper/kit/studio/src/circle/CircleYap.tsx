// Peak Circle #4 shorts in the "yapping" style (Tarek, 26 Nov 2026): the speaker's face fills the 9:16 frame (no card,
// no theater, no frames), tight jump cuts on measured pauses (never inside a sentence), big bold 1–3-word captions
// around the lower third with one gold word, the hook on screen from the first second, a ≈1.08× punch-in on
// alternating cuts, the original voice, light music low, a short end card «Peak Circle · every Wednesday».
// Clips = Mohamed-the guest.mp4 (his own server camera + mic), crop 405x720 → 1080x1920 lanczos, no AI upscale.
//   npx remotion render src/index-circle-yap.tsx yap-test out/circle4-yap/yap-test.mp4 --crf=16
import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import E1AMP from "./circle4-e1amp.json";
import { FPS, Mixed } from "./mixed";
import { CircleOutro, GENERAL, GENERAL_FRAMES } from "./CircleOutro";

const AR = "Cairo, sans-serif";
const LAT = "Outfit, Cairo, sans-serif";
const AMBER = "#FFB547";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const arrive = Easing.bezier(0.1, 0.7, 0.1, 1);
const sec = (s: number) => Math.round(s * FPS);

export type Cap = [number, number, string];            // seconds from the segment's own start; *word* = gold
export type Seg = { src: string; dur: number; punch: boolean; caps: Cap[]; card?: boolean; cover?: [number, number][]; coverSrc?: string;
  split?: { listener: string; listenerName: string; holds: [number, number, string][]; amp: keyof typeof E1AMP } };   // card: a small/soft source shown as a card on its own blur
export type Yap = { id: string; hook: string; who: { name: string; role: string }; segs: Seg[]; end: number };

export const END = GENERAL_FRAMES / FPS;                 // the general Peak Circle outro (26 Nov; the old 1.6 s card was rejected)

const GUEST = { name: "Guest Name", role: "What they do" };
const HAS_AR = /[\u0600-\u06FF]/;

// One entry per short. src = a clip in public/circle<N>-yap/ (whole sentences, cut on pauses);
// caps = [from, to, text] in seconds from the clip's start, *word* = gold; punch = 1.08x push-in.
export const YAPS: Yap[] = [
  { id: "example", hook: "The *hook* line|on two lines", who: GUEST, end: END, segs: [
    { src: "a1", dur: 6.0, punch: false, caps: [[0.2, 1.6, "first words"], [1.6, 3.4, "the *key* word"], [3.4, 5.8, "end of the sentence"]] },
    { src: "a2", dur: 5.0, punch: true, caps: [[0.1, 2.4, "next sentence"], [2.4, 4.9, "the *payoff*"]] },
  ] },
];

export const yapFrames = (y: Yap) => y.segs.reduce((a, s) => a + sec(s.dur), 0) + sec(y.end);

// the hook: on from frame 3, gold marker sweeps the key words
const Hook: React.FC<{ text: string; total: number }> = ({ text, total }) => {
  const f = useCurrentFrame();
  const on = interpolate(f, [2, 9], [0, 1], { ...clamp, easing: arrive });
  const marker = interpolate(f, [8, 20], [0, 1], { ...clamp, easing: arrive });
    if (f >= total) return null;
  return (
    <div style={{ position: "absolute", left: 0, width: 1080, top: 150, display: "flex", flexDirection: "column", alignItems: "center", gap: 10,
      opacity: on, transform: `translateY(${(1 - on) * -16}px) scale(${0.96 + 0.04 * on})` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 12, fontFamily: LAT, fontWeight: 800, fontSize: 26, letterSpacing: 7, color: "#fff",
        textShadow: "0 2px 10px rgba(0,0,0,.7)" }}>
        <span style={{ width: 20, height: 20, borderRadius: "50%", border: `4px solid ${AMBER}`, boxShadow: "0 0 12px rgba(255,181,71,.8)", display: "inline-block" }} />
        PEAK CIRCLE <span style={{ color: AMBER }}>#4</span>
      </div>
      {text.split("|").map((line, li) => {
        const lp = line.split(/(\*[^*]+\*)/g).filter(Boolean);
        return (
          <div key={li} style={{ direction: "rtl", display: "flex", alignItems: "center", whiteSpace: "pre", fontFamily: AR, fontWeight: 900,
            fontSize: line.length > 24 ? 56 : 74, color: "#fff", lineHeight: 1.4, textShadow: "0 4px 24px rgba(0,0,0,.7)" }}>
            {lp.map((p, i) => p.startsWith("*") ? (
              <span key={i} style={{ position: "relative", display: "inline-block", padding: "0 16px", marginLeft: 8, color: marker > 0.5 ? "#1B1408" : "#fff", textShadow: "none" }}>
                <span style={{ position: "absolute", right: 0, top: "16%", height: "76%", width: `${marker * 100}%`, background: AMBER, borderRadius: 12, zIndex: -1 }} />
                <span style={{ unicodeBidi: "isolate" }}>{p.slice(1, -1)}</span>
              </span>) : <span key={i} style={{ unicodeBidi: "isolate" }}>{p}</span>)}
          </div>
        );
      })}
    </div>
  );
};

// big bold 1–3 words, lower third, pop in
const Captions: React.FC<{ caps: Cap[]; top?: number }> = ({ caps, top = 1420 }) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const c = caps.find(([a, b]) => t >= a && t < b);
  if (!c) return null;
  const p = interpolate(f - sec(c[0]), [0, 5], [0, 1], { ...clamp, easing: arrive });
  return (
    <div style={{ position: "absolute", left: 40, width: 1000, top, display: "flex", justifyContent: "center", opacity: p,
      transform: `scale(${0.86 + 0.14 * p})`, lineHeight: 1.3, textAlign: "center",
      filter: "drop-shadow(0 0 3px rgba(0,0,0,.9)) drop-shadow(0 6px 18px rgba(0,0,0,.85))" }}>
      <Mixed text={c[2]} size={((n) => (n > 20 ? 76 : n > 13 ? 92 : 110))(c[2].replace(/\*/g, "").length)} weight={900} />
    </div>
  );
};

// E1 v2 "podcast split" (Tarek, 26 Nov): the speaker's live card on top, a calm listener in HD below, captions in the seam.
// Where the speaker's live picture stalls, his last clean frame holds, darkened, with a small live waveform (his voice goes on).
const Wave: React.FC<{ amp: number[]; f: number }> = ({ amp, f }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 7, height: 70 }}>
    {Array.from({ length: 13 }).map((_, i) => {
      const a = amp[Math.max(0, Math.min(amp.length - 1, f - Math.abs(i - 6)))] ?? 0;
      const h = 10 + 56 * a * (0.55 + 0.45 * Math.abs(Math.sin(f / 3 + i * 1.3)));
      return <div key={i} style={{ width: 9, height: h, borderRadius: 5, background: AMBER, boxShadow: "0 0 10px rgba(255,181,71,.7)" }} />;
    })}
  </div>
);
const SplitView: React.FC<{ s: Seg; who: Yap["who"] }> = ({ s, who }) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const sp = s.split!;
  const amp = E1AMP[sp.amp] as number[];
  const hold = sp.holds.find(([a, b]) => t >= a && t < b);
  const push = interpolate(f, [0, sec(s.dur)], [0, 0.015], clamp);
  const k = (s.punch ? 1.06 : 1) + push;
  const TOP = 300, LIS = 1262;
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, #151a2e 0%, #05070F 75%)" }}>
      <div style={{ position: "absolute", left: 46, top: TOP, width: 988, height: 788, borderRadius: 34, overflow: "hidden",
        boxShadow: "0 30px 90px rgba(0,0,0,.6), 0 0 0 1.5px rgba(255,181,71,.4)" }}>
        <OffthreadVideo src={staticFile(`circle4-yap/${s.src}.mov`)} style={{ width: 988, height: 788, transform: `scale(${k})`, transformOrigin: "50% 40%" }} />
        {hold ? (
          <AbsoluteFill>
            <Img src={staticFile(`circle4-yap/${hold[2]}.png`)} style={{ width: 988, height: 788, transform: `scale(${k})`, transformOrigin: "50% 40%", filter: "brightness(.62)" }} />
            <div style={{ position: "absolute", right: 30, top: 26, display: "flex", alignItems: "center", gap: 14, background: "rgba(10,12,22,.6)",
              borderRadius: 999, padding: "8px 22px" }}>
              <span style={{ width: 14, height: 14, borderRadius: 7, background: "#FF5A4E", boxShadow: "0 0 10px #FF5A4E" }} />
              <span style={{ fontFamily: LAT, fontWeight: 800, fontSize: 26, letterSpacing: 3, color: "#fff" }}>LIVE</span>
              <Wave amp={amp} f={f} />
            </div>
          </AbsoluteFill>
        ) : null}
        <div style={{ position: "absolute", left: 0, top: 630, width: 430, height: 158, borderRadius: "0 22px 0 34px", background: "#0E1222",
          border: "1.5px solid rgba(255,181,71,.55)", display: "flex", flexDirection: "column", justifyContent: "center", paddingLeft: 26 }}>
          <span style={{ fontFamily: LAT, fontWeight: 800, fontSize: 40, color: "#fff" }}>{who.name}</span>
        </div>
      </div>
      <div style={{ position: "absolute", left: 46, top: LIS, width: 988, height: 556, borderRadius: 34, overflow: "hidden",
        boxShadow: "0 30px 90px rgba(0,0,0,.6), 0 0 0 1.5px rgba(255,255,255,.14)" }}>
        <OffthreadVideo src={staticFile(`circle4-yap/${sp.listener}.mp4`)} muted style={{ width: 988, height: 556 }} />
        <div style={{ position: "absolute", left: 18, bottom: 18, background: "rgba(10,12,22,.7)", border: "1px solid rgba(255,255,255,.18)",
          borderRadius: 999, padding: "8px 24px", display: "flex", gap: 12, alignItems: "center" }}>
          <span style={{ fontFamily: LAT, fontWeight: 800, fontSize: 28, color: "#fff" }}>{sp.listenerName}</span>
          <span style={{ fontFamily: AR, fontWeight: 700, fontSize: 26, color: "#C9D0E4" }}>بيسمع</span>
        </div>
      </div>
      <Captions caps={s.caps} top={1098} />
    </AbsoluteFill>
  );
};

const SegView: React.FC<{ s: Seg; who: Yap["who"] }> = ({ s, who }) => {
  const f = useCurrentFrame();
  if (s.split) return <SplitView s={s} who={who} />;
  const push = interpolate(f, [0, sec(s.dur)], [0, 0.015], clamp);       // a slow, small drift so no cut sits dead
  const k = (s.punch ? 1.08 : 1) + push;
  const src = staticFile(`circle4-yap/${s.src}.mov`);
  const t = f / FPS;
  const coverA = (s.cover ?? []).reduce((m, [a, b]) => Math.max(m, interpolate(t, [a - 0.13, a, b, b + 0.13], [0, 1, 1, 0], clamp)), 0);
  if (s.card) {
    // the hall card at natural size (988x788, no upscale) on its own blur; our solid name plate sits exactly over the
    // app's «Guest Two · Guest speaker» label (bottom-left of the card), as on Tarek's #2 tiles
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{ overflow: "hidden" }}>
          <OffthreadVideo src={src} muted style={{ position: "absolute", width: 1080 * 2.4, height: 1920, left: -1080 * 0.7, top: 0, objectFit: "cover",
            filter: "blur(40px) brightness(.42) saturate(1.1)" }} />
        </AbsoluteFill>
        <div style={{ position: "absolute", left: 46, top: 520, width: 988, height: 788, borderRadius: 36, overflow: "hidden",
          boxShadow: "0 30px 90px rgba(0,0,0,.6), 0 0 0 1.5px rgba(255,181,71,.35)" }}>
          <OffthreadVideo src={src} style={{ width: 988, height: 788, transform: `scale(${k})`, transformOrigin: "50% 40%" }} />
          {/* where his live picture stalls (exact duplicate frames ≥0.3 s), the card shows the room at that moment instead */}
          {s.coverSrc ? <AbsoluteFill style={{ opacity: coverA }}><OffthreadVideo src={staticFile(`circle4-yap/${s.coverSrc}.mp4`)} muted style={{ width: 988, height: 788 }} /></AbsoluteFill> : null}
          <div style={{ position: "absolute", left: 0, top: 630, width: 430, height: 158, borderRadius: "0 22px 0 34px", background: "#0E1222",
            border: "1.5px solid rgba(255,181,71,.55)", display: "flex", flexDirection: "column", justifyContent: "center", paddingLeft: 26 }}>
            <span style={{ fontFamily: LAT, fontWeight: 800, fontSize: 40, color: "#fff" }}>{who.name}</span>
            {who.role ? <span style={{ fontFamily: LAT, fontWeight: 500, fontSize: 26, color: "#C9D0E4" }}>{who.role}</span> : null}
          </div>
        </div>
        <Captions caps={s.caps} top={1395} />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <OffthreadVideo src={src} style={{ width: 1080, height: 1920, transform: `scale(${k})`, transformOrigin: "50% 30%" }} />
      <Captions caps={s.caps} />
    </AbsoluteFill>
  );
};

const NameBar: React.FC<{ who: Yap["who"] }> = ({ who }) => {
  const f = useCurrentFrame();
  const a = interpolate(f, [10, 18, sec(3.4), sec(3.8)], [0, 1, 1, 0], clamp);
  return (
    <div style={{ position: "absolute", left: 0, width: 1080, top: 1640, display: "flex", justifyContent: "center", opacity: a }}>
      <div style={{ background: "rgba(10,12,22,.62)", border: "1px solid rgba(255,255,255,.18)", borderRadius: 999, padding: "10px 34px 12px",
        display: "flex", alignItems: "center", gap: 16 }}>
        <span style={{ fontFamily: LAT, fontWeight: 800, fontSize: 34, color: "#fff" }}>{who.name}</span>
        {who.role ? <span style={{ width: 8, height: 8, borderRadius: 4, background: AMBER }} /> : null}
        {who.role ? <span style={{ fontFamily: HAS_AR.test(who.role) ? AR : LAT, fontWeight: HAS_AR.test(who.role) ? 700 : 500, fontSize: 34, color: "#E9ECF5",
          direction: HAS_AR.test(who.role) ? "rtl" : "ltr" }}>{who.role}</span> : null}
      </div>
    </div>
  );
};

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const a = interpolate(f, [0, 8], [0, 1], { ...clamp, easing: arrive });
  const r = 150 + 10 * Math.sin(f / 7);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #1A1E33 0%, #05070F 70%)", alignItems: "center", justifyContent: "center", opacity: a }}>
      <div style={{ width: r * 2, height: r * 2, borderRadius: "50%", border: `10px solid ${AMBER}`, boxShadow: "0 0 40px rgba(255,181,71,.8), inset 0 0 30px rgba(255,181,71,.5)",
        marginBottom: 70, transform: `scale(${0.9 + 0.1 * a})` }} />
      <div style={{ fontFamily: LAT, fontWeight: 800, fontSize: 72, letterSpacing: 8, color: "#fff" }}>PEAK CIRCLE</div>
      <div style={{ fontFamily: LAT, fontWeight: 500, fontSize: 52, color: AMBER, marginTop: 10 }}>every Wednesday</div>
    </AbsoluteFill>
  );
};

export const CircleYap: React.FC<{ id: string }> = ({ id }) => {
  const y = YAPS.find((x) => x.id === id)!;
  const starts: number[] = [];
  let at = 0;
  for (const s of y.segs) { starts.push(at); at += sec(s.dur); }
  const talk = at;
  return (
    <AbsoluteFill style={{ background: "#05070F" }}>
      <Audio src={staticFile("circle3-teaser/wait-a.mp3")} loop
        volume={(fr) => interpolate(fr, [0, 10, talk - 8, talk + 2], [0, 0.08, 0.08, 0], clamp)} />
      {y.segs.map((s, i) => (
        <Sequence key={s.src} from={starts[i]} durationInFrames={sec(s.dur)}><SegView s={s} who={y.who} /></Sequence>
      ))}
      {/* a soft top shade so the hook reads over any background */}
      <Sequence durationInFrames={talk}>
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.45) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 58%, rgba(0,0,0,.35) 100%)" }} />
        <Hook text={y.hook} total={talk} />
        {y.segs[0].card || y.segs[0].split ? null : <NameBar who={y.who} />}
      </Sequence>
      <Sequence from={talk} durationInFrames={sec(y.end)}><CircleOutro {...GENERAL} /></Sequence>
    </AbsoluteFill>
  );
};
