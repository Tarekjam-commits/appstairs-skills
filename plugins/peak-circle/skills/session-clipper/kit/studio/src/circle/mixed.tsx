// FPS + mixed Arabic/Latin text, shared by the Circle templates.
import React from "react";

export const FPS = 30;
const AR = "Cairo, sans-serif";
const LAT = "Outfit, Cairo, sans-serif";
const AMBER = "#FFB547";
const HAS_AR = /[\u0600-\u06FF]/;
const LATIN_RUN = /([A-Za-z][A-Za-z0-9 ,.'’-]*[A-Za-z0-9!?.]|[A-Za-z])/g;

export const Mixed: React.FC<{ text: string; size: number; weight?: number; color?: string; gold?: string }> = ({ text, size, weight = 900, color = "#fff", gold = AMBER }) => {
  const parts = text.split(/(\*[^*]+\*)/g).filter(Boolean).map((p) => (p.startsWith("*") ? { t: p.slice(1, -1), g: true } : { t: p, g: false }));
  if (!HAS_AR.test(text.replace(/\*/g, ""))) {
    return <span style={{ direction: "ltr", unicodeBidi: "isolate", whiteSpace: "pre", fontFamily: LAT, fontWeight: Math.min(weight, 800), fontSize: size * 0.92, color }}>
      {parts.map((p, i) => <span key={i} style={{ color: p.g ? gold : color }}>{p.t}</span>)}</span>;
  }
  return (
    <span style={{ direction: "rtl", unicodeBidi: "isolate", whiteSpace: "pre", fontFamily: AR, fontWeight: weight, fontSize: size, color }}>
      {parts.map((p, i) => p.t.split(LATIN_RUN).filter((x) => x !== "").map((run, j) => /^[A-Za-z]/.test(run)
        ? <span key={`${i}-${j}`} style={{ display: "inline-block", direction: "ltr", unicodeBidi: "isolate", whiteSpace: "pre", fontFamily: LAT, fontWeight: Math.min(weight, 800), fontSize: size * 0.92, color: p.g ? gold : color }}>{run}</span>
        : <span key={`${i}-${j}`} style={{ color: p.g ? gold : color }}>{run}</span>))}
    </span>
  );
};
