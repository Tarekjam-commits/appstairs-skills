// Peak Circle outro (17 Nov 2026) — v3 "In the Circle". Tarek rejected the voxel/cinema-view take as cringe:
// "a subtle element from the Peak Circle that shows how premium and elegant the scene is, not pixel or Minecraft".
// So the hall is drawn with LIGHT only: the ◯ of the PEAK CIRCLE sign drops to the floor and becomes the stage's
// ring, a spotlight snaps on and reveals the speaker's real photo standing inside it, the topic is projected big on
// the back wall behind them, the seats are soft points of light around the stage (out of focus near the camera),
// applause is a ripple of light through the seats, and the one empty seat becomes the CTA.
// One real camera: every floor element is projected from 3D per frame, so the dolly and drift give true parallax.
// Sound: only the Circle hook (v1a-hook-first); every hit sits on one of its oud plucks.
//   npx remotion render src/index-circle-outro.tsx circle-outro out/circle-outro/suhaib-outro-raw.mp4 --crf=16
import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

export const OUTRO_FPS = 30;
export const OUTRO_W = 1080;
export const OUTRO_H = 1920;
export const OUTRO_FRAMES = 195;    // the outro that ends every Circle video (6.5 s)
export const TEASER_FRAMES = 270;   // the same piece on its own, with a longer hold (9 s): Stories, reminders

export type OutroProps = {
  circleNo: number;
  topic: string;          // projected on the back wall, word by word
  hook: string;           // small amber line above the topic
  speaker: string;        // Arabic full name
  role: string;           // Latin role line (swaps to the date)
  cutout: string;         // staticFile path: the speaker cut out of the background (tools/circle_outro_cutout.sh)
  cutoutW?: number;       // width on screen at rest (px)
  cutoutTop?: number;     // top of the cutout image on screen (px)
  label: string;          // «الجاي على المسرح»
  dateLine: string;       // «الأربعاء 18 نوفمبر · 8 م دبي»
  cta: string;
  ctaW?: number;          // pill width (px)
  link: string;
  seed?: number;          // seat sparkle pattern
  mute?: boolean;         // no hook sound (when a parent cut plays the music)
  textDy?: number;        // moves the name block (label, name, role, date) up or down; for an empty spotlight
  topicSize?: number;     // font size of the topic on the back wall (default 186; long topics need less)
  variant?: "speaker" | "general";   // general (26 Nov, Tarek): no speaker, no date; says what Peak Circle is
  lines?: [string, string, string];  // general: title, line 2, line 3 (word by word on the plucks)
};

// the general outro (Tarek, 26 Nov: «مش عاجبني خالص» on the old end card): the ring lands, the seats light arc by arc into
// a circle of people, one amber seat stays empty, and the wall says what Peak Circle is. ~5 s.
export const GENERAL_FRAMES = 150;
export const GENERAL: OutroProps = {
  circleNo: 0, topic: "", hook: "", speaker: "", role: "", cutout: "", label: "", dateLine: "", link: "",
  cta: "Save your seat · free", variant: "general", seed: 4,
  lines: ["PEAK CIRCLE", "Where we connect every Wednesday", "and share what's working in business."],
};

export const EXAMPLE: OutroProps = {
  circleNo: 1,
  topic: "الموضوع",
  hook: "سؤال الحلقة؟",
  speaker: "اسم الضيف",
  role: "What they do",
  cutout: "circle-outro/empty-cut.png",
  label: "الجاي على المسرح",
  dateLine: "الأربعاء · 8 م دبي",
  cta: "احجز كرسيك مجاناً",
  link: "اللينك في البايو",
  seed: 3,
};

// ── type + curves (STUDIO-PLAYBOOK §2.1) ──
const AR = "Cairo, sans-serif";
const LAT = "Outfit, Cairo, sans-serif";
const AMBER = "#FFB547";
const arrive = Easing.bezier(0.1, 0.7, 0.1, 1);
const leave = Easing.bezier(0.3, 0, 0.8, 0.2);
const moveE = Easing.bezier(0.2, 0, 0, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ramp = (f: number, a: number, b: number, e: (n: number) => number = moveE) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
const hit = (f: number, at: number, decay = 14) => (f < at ? 0 : Math.exp(-(f - at) / decay));

// ── beat sheet (frames @30) on the hook's plucks: 0.14 0.49 1.02 1.39 1.93 2.46 3.34 3.88 4.25 s ──
const T = {
  drop: 3, land: 15,        // the ◯ drops to the floor; spotlight snaps on (0.49 s)
  w1: 30, wStep: 11,        // topic words (1.02, 1.39 s)
  hook: 50,
  label: 57, name: 60,      // (1.93 s)
  role: 70,
  clap1: 74, clap2: 100,    // applause ripples (2.46 s strongest, 3.34 s)
  swap: 107, date: 116,     // role leaves, then the date lands (3.88 s)
  seat: 127,                // the empty seat lights (4.25 s)
  pill: 130, link: 146,
};
const TG = { title: 30, l2: 42, l3: 58, wStep: 4, seat: 100, pill: 116 };
// applause ripples through the seats, each on a pluck (2.46, 3.34, 5.32, 7.11 s); the long cut gets the later ones
const CLAPS = [T.clap1, T.clap2, 160, 213];

// ── the camera and the stage, in world units (ring centre = origin, floor y = 0) ──
const F = 1692, HC = 2.2, R_RING = 2.6, HORIZON = 958, D_REST = 10;
type Cam = { d: number; x: number };
const camAt = (f: number, total: number): Cam => {
  const push = spring({ frame: f - T.drop, fps: OUTRO_FPS, config: { mass: 1, stiffness: 48.7, damping: 14 } });
  return {
    d: 12.4 - 1.85 * push - 0.7 * ramp(f, 22, total, Easing.out(Easing.quad)),
    x: -0.2 + 0.4 * ramp(f, 0, total, Easing.inOut(Easing.sin)),
  };
};
type P = { x: number; y: number; k: number; z: number };
const proj = (c: Cam, wx: number, wy: number, wz: number): P => {
  const z = c.d + wz, k = F / z;
  return { x: 540 + (wx - c.x) * k, y: HORIZON + (HC - wy) * k, k, z };
};
// a flat layer standing at depth `dz` behind (+) the ring centre, laid out for the rest camera
const plane = (c: Cam, dz: number): React.CSSProperties => {
  const s = (D_REST + dz) / (c.d + dz);
  return { position: "absolute", left: 0, top: 0, width: OUTRO_W, height: OUTRO_H, transformOrigin: `540px ${HORIZON}px`,
    transform: `translateX(${-c.x * F / (c.d + dz)}px) scale(${s})` };
};

// ── masked reveal (playbook §4.9): right → left for Arabic, left → right for Latin ──
const Wipe: React.FC<{ at: number; out?: number; dur?: number; ltr?: boolean; children: React.ReactNode; style?: React.CSSProperties }> = ({ at, out, dur = 12, ltr, children, style }) => {
  const f = useCurrentFrame();
  const p = ramp(f, at, at + dur, arrive);
  const q = out === undefined ? 0 : ramp(f, out, out + 7, leave);
  if (p <= 0 || q >= 1) return null;
  const clip = ltr ? `inset(-25% ${(1 - p) * 100}% -25% ${q * 100}%)` : `inset(-25% ${q * 100}% -25% ${(1 - p) * 100}%)`;
  return <div style={{ ...style, clipPath: clip, transform: `translateX(${(ltr ? -1 : 1) * (1 - p) * 8}px)` }}>{children}</div>;
};

// ── the ring: a neon tube, the ◯ of the hall's sign. m = 0 facing the camera (the mark), 1 on the floor (the stage) ──
const ringPoint = (m: number, t: number): [number, number, number] => {
  const a = m * Math.PI / 2;                              // tilt: 0 = upright, 90° = flat on the floor
  const R = interpolate(m, [0, 1], [0.86, R_RING]);
  const cy = interpolate(m, [0, 1], [HC + 1.12, 0]);
  return [R * Math.cos(t), cy + R * Math.sin(t) * Math.cos(a), -R * Math.sin(t) * Math.sin(a)];
};
const Ring: React.FC<{ c: Cam; m: number; f: number; part: "back" | "front"; glow: number }> = ({ c, m, f, part, glow }) => {
  const N = 180, tube = interpolate(m, [0, 1], [0.052, 0.034]);
  const sweep = (f * 0.085) % (Math.PI * 2);              // one specular highlight travelling round the tube
  const segs: React.ReactNode[] = [];
  for (let i = 0; i < N; i++) {
    const t0 = (i / N) * Math.PI * 2, t1 = ((i + 1) / N) * Math.PI * 2, tm = (t0 + t1) / 2;
    const w = ringPoint(m, tm);
    const isBack = w[2] > 0.02;
    if ((part === "back") !== isBack) continue;
    const a = proj(c, ...ringPoint(m, t0)), b = proj(c, ...ringPoint(m, t1)), mid = proj(c, ...w);
    let dA = Math.abs(tm - sweep); dA = Math.min(dA, Math.PI * 2 - dA);
    const hi = Math.exp(-(dA * dA) / 0.09);
    const col = `rgb(255,${Math.round(181 + 60 * hi + 30 * glow)},${Math.round(71 + 150 * hi + 60 * glow)})`;
    segs.push(<line key={i} x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={col} strokeWidth={tube * 2 * mid.k * (1 + 0.25 * glow)} strokeLinecap="round" />);
  }
  return (
    <svg width={OUTRO_W} height={OUTRO_H} style={{ position: "absolute", inset: 0, overflow: "visible",
      filter: `drop-shadow(0 0 ${10 + 10 * glow}px rgba(255,181,71,.95)) drop-shadow(0 0 ${34 + 40 * glow}px rgba(255,181,71,${0.55 + 0.3 * glow}))` }}>{segs}</svg>
  );
};

// ── the seats: soft lights on the floor, in arcs around the stage (the camera sits among them) ──
const ROWS = [3.2, 3.66, 4.12, 4.6, 5.1];
const SPACING = 0.42;
type Seat = { row: number; th: number; r: number; tw: number; cta: boolean };
const rng = (seed: number) => { let s = seed * 9301 + 49297; return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; }; };
const buildSeats = (seed: number): Seat[] => {
  const r = rng(seed); const out: Seat[] = [];
  ROWS.forEach((R, row) => {
    const dth = SPACING / R, n = Math.floor(1.78 / dth);
    for (let j = 0; j < n; j++) for (const sgn of [-1, 1]) out.push({ row, th: sgn * (j + 0.5) * dth, r: r(), tw: r() * 40, cta: row === 0 && j === 0 && sgn === 1 });
  });
  return out;
};
const seatWorld = (s: Seat): [number, number, number] => [ROWS[s.row] * Math.sin(s.th), 0, -ROWS[s.row] * Math.cos(s.th)];

const Seats: React.FC<{ c: Cam; f: number; seats: Seat[]; row: number; claps: number[]; general?: boolean }> = ({ c, f, seats, row, claps, general }) => {
  const blur = [0, 0.8, 2.2, 4.2, 6.5][row];            // out of focus toward the camera
  return (
    <div style={{ position: "absolute", inset: 0, filter: blur ? `blur(${blur}px)` : undefined }}>
      {seats.filter((s) => s.row === row).map((s, i) => {
        const p = proj(c, ...seatWorld(s));
        if (p.x < -80 || p.x > 1160 || p.y > 2000) return null;
        // people arrive: a wave from the far sides round to the front, row by row
        const onAt = general ? T.land + 6 + row * 9 + (Math.abs(s.th) / 1.78) * 10 + s.tw * 0.08   // arc by arc, from the front outwards
          : T.land + 3 + row * 4 + (1 - Math.abs(s.th) / 1.78) * 16 + s.tw * 0.12;
        const on = spring({ frame: f - onAt, fps: OUTRO_FPS, config: { mass: 1, stiffness: 322, damping: 35.9 } });
        if (on <= 0.001) return null;
        // applause: a ripple of light travelling outward from the stage
        const ripple = Math.min(1.2, claps.reduce((a, at, j) => a + (j ? 0.8 : 1) * hit(f, at + row * 4 + Math.abs(s.th) * 3, 9), 0));
        const tw = 0.86 + 0.14 * Math.sin((f + s.tw) / 9);
        if (s.cta) {
          const seatAt = general ? TG.seat : T.seat;
          const lit = ramp(f, seatAt, seatAt + 5), gone = general ? 0 : ramp(f, T.pill, T.pill + 4);
          const rad = 0.075 * p.k * (1 + 0.5 * hit(f, seatAt, 6) + (general ? 0.12 * Math.sin(f / 6) * lit : 0));
          return <div key={i} style={{ position: "absolute", left: p.x - rad, top: p.y - rad, width: rad * 2, height: rad * 2, borderRadius: "50%", boxSizing: "border-box", opacity: on * (1 - gone),
            border: `${Math.max(2, rad * 0.22)}px solid ${AMBER}`, background: `rgba(255,181,71,${lit})`, boxShadow: `0 0 ${14 + 40 * lit}px rgba(255,181,71,${0.5 + 0.4 * lit})` }} />;
        }
        const rad = (0.062 + 0.034 * s.r) * p.k * on * (1 + 0.6 * ripple);
        const a = Math.min(1, (0.22 + 0.78 * s.r * s.r) * tw * (0.45 + 0.55 * Math.min(1, 9 / p.z)) + 0.8 * ripple);
        return <div key={i} style={{ position: "absolute", left: p.x - rad, top: p.y - rad, width: rad * 2, height: rad * 2, borderRadius: "50%", opacity: a,
          background: `radial-gradient(circle, rgba(${ripple > 0.15 ? "255,236,205" : "236,241,255"},1) 0%, rgba(150,178,255,.85) 26%, rgba(94,143,255,.28) 55%, transparent 72%)` }} />;
      })}
    </div>
  );
};

// ── light in the air: dust in the beam, and the room's applause rising as sparks ──
const Motes: React.FC<{ c: Cam; f: number; seed: number; on: number }> = ({ c, f, seed, on }) => {
  const r = rng(seed + 11);
  return (
    <>
      {[...Array(46)].map((_, i) => {
        const x0 = (r() - 0.5) * 3.6, y0 = r() * 6.2, z0 = (r() - 0.5) * 3.2, sp = 0.004 + r() * 0.006, ph = r() * 100, sz = 1.6 + r() * 2.6;
        const p = proj(c, x0 + 0.12 * Math.sin((f + ph) / 37), (y0 + f * sp) % 6.2, z0);
        const inBeam = Math.max(0, 1 - Math.abs(x0) / (0.5 + 1.5 * (1 - ((y0 + f * sp) % 6.2) / 6.2)));
        return <div key={i} style={{ position: "absolute", left: p.x, top: p.y, width: sz, height: sz, borderRadius: "50%", background: "#E8EEFF", opacity: on * inBeam * (0.25 + 0.3 * Math.sin((f + ph) / 11) ** 2), filter: "blur(.6px)" }} />;
      })}
    </>
  );
};
const Sparks: React.FC<{ c: Cam; f: number; seats: Seat[]; seed: number }> = ({ c, f, seats, seed }) => {
  const r = rng(seed + 29);
  const pool = seats.filter((s) => s.row < 3 && !s.cta);
  return (
    <>
      {[...Array(34)].map((_, i) => {
        const s = pool[Math.floor(r() * pool.length)], w = seatWorld(s);
        const at = (i < 20 ? T.clap1 : T.clap2) + 2 + r() * 16, life = 46 + r() * 30, rise = 1.3 + r() * 1.6, sway = (r() - 0.5) * 0.5, sz = 3 + r() * 4;
        const t = (f - at) / life;
        if (t < 0 || t > 1) return null;
        const e = 1 - (1 - t) * (1 - t);
        const p = proj(c, w[0] + sway * e, rise * e, w[2]);
        return <div key={i} style={{ position: "absolute", left: p.x - sz / 2, top: p.y - sz / 2, width: sz, height: sz, borderRadius: "50%", background: "#FFE2B0", opacity: Math.sin(Math.PI * t) * 0.9,
          boxShadow: "0 0 10px 2px rgba(255,181,71,.8)" }} />;
      })}
    </>
  );
};

// an expanding wave on the floor at each applause hit
const FloorWave: React.FC<{ c: Cam; f: number; at: number }> = ({ c, f, at }) => {
  const t = (f - at) / 34;
  if (t < 0 || t > 1) return null;
  const R = R_RING + 0.2 + 3.4 * (1 - (1 - t) * (1 - t));
  const pts = [...Array(121)].map((_, i) => { const th = (i / 120) * Math.PI * 2; const p = proj(c, R * Math.cos(th), 0, -R * Math.sin(th)); return `${p.x.toFixed(1)},${p.y.toFixed(1)}`; }).join(" ");
  return <svg width={OUTRO_W} height={OUTRO_H} style={{ position: "absolute", inset: 0, overflow: "visible", filter: "blur(7px)" }}><polyline points={pts} fill="none" stroke={AMBER} strokeWidth={9} opacity={0.3 * (1 - t) * (1 - t)} /></svg>;
};

const Grain: React.FC<{ f: number }> = ({ f }) => (
  <svg width={OUTRO_W} height={OUTRO_H} style={{ position: "absolute", inset: 0, opacity: 0.08, mixBlendMode: "overlay", pointerEvents: "none" }}>
    <filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={f % 12} /></filter>
    <rect width="100%" height="100%" filter="url(#g)" />
  </svg>
);

export const CircleOutro: React.FC<OutroProps> = (o) => {
  const f = useCurrentFrame();
  const { durationInFrames: total } = useVideoConfig();
  const c = camAt(f, total);
  const G = o.variant === "general";
  const claps = CLAPS.filter((x) => x < total - 30);
  const seats = React.useMemo(() => buildSeats(o.seed ?? 1), [o.seed]);
  const m = ramp(f, T.drop, T.land);                                              // the mark → the stage ring
  // the spotlight snaps on with one flicker, on the pluck
  const spot = interpolate(f, [T.land - 2, T.land - 1, T.land, T.land + 1, T.land + 3], [0, 0.55, 0.15, 1, 1], clamp);
  const lit = ramp(f, T.land, T.land + 12, arrive);                                // the speaker comes out of the dark
  const glow = Math.min(1, hit(f, T.land, 9) + claps.reduce((a, at, j) => a + (j ? 0.7 : 0.9) * hit(f, at, 10), 0) + 0.8 * hit(f, G ? TG.seat : T.seat, 8));
  const rc = proj(c, 0, 0, 0);
  const rx = R_RING * rc.k, ry = rx * HC / rc.z;

  // the sign's lettering: under the mark at first, then it rises to the top of the frame
  const lm = ramp(f, T.drop, T.land + 6);
  const mark0 = proj(c, 0, HC + 1.12, 0);
  const letterY = interpolate(lm, [0, 1], [mark0.y + 190, 176]);
  const letterS = interpolate(lm, [0, 1], [1.2, 1]);

  // the speaker
  const PW = o.cutoutW ?? 820, PTOP = o.cutoutTop ?? 398, PH = PW * 1789 / 1200;
  const words = o.topic.split(" ");
  const dy = o.textDy ?? 0;

  // the CTA: the empty seat becomes the button
  const ctaSeat = seats.find((s) => s.cta)!;
  const cs = proj(c, ...seatWorld(ctaSeat));
  const pillAt = G ? TG.pill : T.pill;
  const pm = ramp(f, pillAt, pillAt + 15);
  const PILLW = o.ctaW ?? (G ? 600 : 520), PILLH = 92;
  const pw = interpolate(pm, [0, 1], [0.15 * cs.k, PILLW]), ph = interpolate(pm, [0, 1], [0.15 * cs.k, PILLH]);
  const px = interpolate(pm, [0, 1], [cs.x, G ? 540 : 540 + (proj(c, 0, 0, -ROWS[0]).x - 540)]), py = G ? interpolate(pm, [0, 1], [cs.y, 1668]) : cs.y + interpolate(pm, [0, 1], [0, 6]);
  const lines = o.lines ?? ["", "", ""];
  const Words: React.FC<{ text: string; at: number; size: number; weight: number; color: string; top: number }> = ({ text, at, size, weight, color, top }) => (
    <div style={{ position: "absolute", left: 0, width: 1080, top, display: "flex", justifyContent: "center", gap: size * 0.28, fontFamily: LAT, fontWeight: weight, fontSize: size, color, whiteSpace: "nowrap", lineHeight: 1.2 }}>
      {text.split(" ").map((w, i) => {
        const p = ramp(f, at + i * TG.wStep, at + i * TG.wStep + 10, arrive);
        return <span key={i} style={{ display: "inline-block", opacity: p, clipPath: `inset(-20% ${(1 - p) * 100}% -20% 0)`, transform: `translateY(${(1 - p) * 14}px)` }}>{w}</span>;
      })}
    </div>
  );

  return (
    <AbsoluteFill style={{ background: "#05070F", overflow: "hidden" }}>
      {o.mute ? null : <Audio src={staticFile("circle-outro/hook.mp3")} volume={(fr) => interpolate(fr, [0, total - 16, total - 1], [1, 1, 0], clamp)} />}

      {/* ── the back wall: navy, a breath of blue, velvet at the edges, the topic projected on it ── */}
      <div style={plane(c, 6)}>
        <div style={{ position: "absolute", inset: -500, background: "radial-gradient(ellipse 62% 46% at 50% 40%, #131C3A 0%, #0A0F1E 52%, #05070F 100%)" }} />
        {[0, 1].map((side) => (
          <div key={side} style={{ position: "absolute", top: -300, height: 1700, width: 300, [side ? "right" : "left"]: -190, opacity: 0.5 + 0.5 * spot, filter: "blur(5px)",
            background: "repeating-linear-gradient(90deg, rgba(42,74,170,.34) 0 26px, rgba(14,24,62,.5) 26px 60px)",
            WebkitMaskImage: `linear-gradient(${side ? 270 : 90}deg, #000 25%, transparent 100%)` } as React.CSSProperties} />
        ))}
        {G ? null : (
          <>
            <Wipe at={T.hook} style={{ position: "absolute", left: 0, width: 1080, top: 250, textAlign: "center", direction: "rtl", fontFamily: AR, fontWeight: 700, fontSize: 40, color: AMBER, whiteSpace: "nowrap" }}>{o.hook}</Wipe>
            <div style={{ position: "absolute", left: 0, width: 1080, top: 268, display: "flex", justifyContent: "center", direction: "rtl", gap: 46, fontFamily: AR, fontWeight: 900, fontSize: o.topicSize ?? 186, lineHeight: 1.5, whiteSpace: "nowrap",
              filter: "drop-shadow(0 0 40px rgba(120,150,255,.45))" }}>
              {words.map((w, i) => {
                const at = T.w1 + i * T.wStep, p = ramp(f, at, at + 11, arrive);
                return <span key={i} style={{ display: "inline-block", padding: "0 6px 40px", clipPath: `inset(-10% 0 -10% ${(1 - p) * 100}%)`, transform: `translateX(${(1 - p) * 10}px)`, visibility: p > 0 ? "visible" : "hidden",
                  backgroundImage: "linear-gradient(#FFFFFF 38%, #B4C1EC 78%)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>{w}</span>;
              })}
            </div>
          </>
        )}
      </div>

      {/* general: what Peak Circle is, in screen space (a small drift with the camera, never cut by the frame) */}
      {G ? (
        <div style={{ position: "absolute", inset: 0, transform: `translateX(${-c.x * 24}px)` }}>
            {/* the title: the sign's lettering, big, with the Peak mark; then the two lines word by word on the plucks */}
            <div style={{ position: "absolute", left: 0, width: 1080, top: 520, display: "flex", justifyContent: "center", alignItems: "center", gap: 26,
              opacity: ramp(f, TG.title, TG.title + 8), transform: `scale(${1.06 - 0.06 * ramp(f, TG.title, TG.title + 18, arrive)})`, filter: "drop-shadow(0 0 40px rgba(120,150,255,.45))" }}>
              <Img src={staticFile("peakbrand/peak-symbol-gradient.svg")} style={{ height: 92 }} />
              <span style={{ fontFamily: LAT, fontWeight: 800, fontSize: 96, letterSpacing: interpolate(ramp(f, TG.title, TG.title + 20, arrive), [0, 1], [18, 9]),
                backgroundImage: "linear-gradient(#FFFFFF 40%, #B4C1EC 85%)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>{lines[0]}</span>
            </div>
            <Words text={lines[1]} at={TG.l2} size={52} weight={800} color="#FFFFFF" top={680} />
            <Words text={lines[2]} at={TG.l3} size={46} weight={500} color={AMBER} top={752} />
        </div>
      ) : null}

      {/* ── the spotlight: a beam through the haze, and its pool on the floor ── */}
      <div style={{ position: "absolute", inset: 0, opacity: spot }}>
        <div style={{ position: "absolute", inset: 0, filter: "blur(38px)" }}>
          <div style={{ position: "absolute", inset: 0,
            clipPath: `polygon(${rc.x - 70}px -80px, ${rc.x + 70}px -80px, ${rc.x + rx * 1.02}px ${rc.y}px, ${rc.x - rx * 1.02}px ${rc.y}px)`,
            background: "linear-gradient(rgba(190,208,255,.34) 0%, rgba(170,190,255,.16) 55%, rgba(255,214,160,.12) 100%)" }} />
        </div>
        <div style={{ position: "absolute", left: rc.x - rx, top: rc.y - ry, width: rx * 2, height: ry * 2, borderRadius: "50%", filter: "blur(10px)",
          background: `radial-gradient(ellipse, rgba(255,196,120,${0.2 + 0.22 * glow}) 0%, rgba(255,181,71,.10) 50%, transparent 74%)` }} />
        <Motes c={c} f={f} seed={o.seed ?? 1} on={1} />
      </div>

      {/* the far half of the ring passes behind the speaker */}
      <Ring c={c} m={m} f={f} part="back" glow={glow} />

      {G ? null : (<>
      {/* ── the speaker, in the light ── */}
      <div style={plane(c, 0)}>
        <div style={{ position: "absolute", left: 540 - PW / 2, top: PTOP, width: PW, height: PH, opacity: ramp(f, T.land - 4, T.land),
          filter: `brightness(${0.05 + 0.95 * lit}) contrast(${1.25 - 0.2 * lit}) saturate(${0.6 + 0.45 * lit})`,
          WebkitMaskImage: "linear-gradient(#000 0%, #000 44%, rgba(0,0,0,.5) 54%, transparent 63%)" }}>
          <Img src={staticFile(o.cutout)} style={{ width: "100%", height: "100%" }} />
        </div>
        {/* who is on stage: in the dark under the light, never over the face */}
        <div style={{ position: "absolute", left: 140, top: 1010 + dy, width: 800, height: 260, borderRadius: "50%", filter: "blur(40px)", background: "rgba(5,7,15,.72)", opacity: ramp(f, T.label - 6, T.label + 6) }} />
        <Wipe at={T.label} style={{ position: "absolute", left: 0, width: 1080, top: 1040 + dy, textAlign: "center", direction: "rtl", fontFamily: AR, fontWeight: 800, fontSize: 38, color: AMBER, whiteSpace: "nowrap" }}>{o.label}</Wipe>
        <Wipe at={T.name} dur={14} style={{ position: "absolute", left: 0, width: 1080, top: 1078 + dy, textAlign: "center", direction: "rtl", fontFamily: AR, fontWeight: 900, fontSize: 96, lineHeight: 1.3, color: "#fff", whiteSpace: "nowrap", textShadow: "0 4px 30px rgba(0,0,0,.6)" }}>{o.speaker}</Wipe>
        <Wipe at={T.role} out={T.swap} ltr style={{ position: "absolute", left: 0, width: 1080, top: 1202 + dy, textAlign: "center", fontFamily: LAT, fontWeight: 500, fontSize: 34, letterSpacing: 0.5, color: "#C9D0E4", whiteSpace: "nowrap" }}>{o.role}</Wipe>
        <Wipe at={T.date} style={{ position: "absolute", left: 0, width: 1080, top: 1194 + dy, textAlign: "center", direction: "rtl", fontFamily: AR, fontWeight: 800, fontSize: 42, color: "#fff", whiteSpace: "nowrap" }}>{o.dateLine}</Wipe>
      </div>

      </>)}

      {/* ── the floor in front of the stage: the applause wave, the near half of the ring, the seats ── */}
      {claps.map((at) => <FloorWave key={at} c={c} f={f} at={at} />)}
      <Ring c={c} m={m} f={f} part="front" glow={glow} />
      {ROWS.map((_, row) => <Seats key={row} c={c} f={f} seats={seats} row={row} claps={claps} general={G} />)}
      <Sparks c={c} f={f} seats={seats} seed={o.seed ?? 1} />

      {/* the empty seat becomes the button */}
      {f >= pillAt ? (
        <div style={{ position: "absolute", left: px - pw / 2, top: py - ph / 2, width: pw, height: ph, borderRadius: 999, background: AMBER, overflow: "hidden", display: "flex", alignItems: "center", justifyContent: "center",
          boxShadow: `0 0 ${50 + 30 * hit(f, pillAt + 14, 10)}px rgba(255,181,71,.5), 0 16px 40px rgba(0,0,0,.5)` }}>
          <span style={G ? { fontFamily: LAT, fontWeight: 800, fontSize: 44, lineHeight: 1.2, color: "#1B1408", whiteSpace: "nowrap", opacity: ramp(f, pillAt + 9, pillAt + 13) }
            : { fontFamily: AR, fontWeight: 900, fontSize: 50, lineHeight: 1.2, color: "#1B1408", direction: "rtl", whiteSpace: "nowrap", marginTop: -8, opacity: ramp(f, T.pill + 9, T.pill + 13) }}>{o.cta}</span>
        </div>
      ) : null}
      {G ? null : <Wipe at={T.link} style={{ position: "absolute", left: 0, width: 1080, top: py + PILLH / 2 + 14, textAlign: "center", direction: "rtl", fontFamily: AR, fontWeight: 700, fontSize: 32, color: "#E9ECF5", textShadow: "0 2px 12px #000", whiteSpace: "nowrap" }}>{o.link}</Wipe>}

      {/* ── the sign: ◯ is the ring itself; its lettering rises to the top and stays ── */}
      {G ? null : <div style={{ position: "absolute", left: 0, width: 1080, top: letterY, display: "flex", justifyContent: "center", alignItems: "center", gap: 18, transform: `scale(${letterS})`,
        fontFamily: LAT, fontWeight: 800, fontSize: 40, letterSpacing: 9, color: "#fff", whiteSpace: "nowrap" }}>
        {lm >= 1 ? <Wipe at={T.land + 6} dur={8} ltr><Img src={staticFile("peakbrand/peak-symbol-gradient.svg")} style={{ height: 46, display: "block" }} /></Wipe> : null}
        <span>PEAK CIRCLE <span style={{ color: AMBER }}>#{o.circleNo}</span></span>
      </div>}

      {/* lens */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, transparent 52%, rgba(0,0,0,.6) 100%)", pointerEvents: "none" }} />
      <Grain f={f} />
    </AbsoluteFill>
  );
};
