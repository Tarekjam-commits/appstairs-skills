// Peak Circle outro entry (17 Nov 2026): bundles only the outro, so nothing else in Root can break its render.
//   npx remotion render src/index-circle-outro.tsx circle-outro out/circle-outro/outro-raw.mp4 --crf=16     (6.5 s outro)
//   npx remotion render src/index-circle-outro.tsx circle-teaser out/circle-outro/teaser-raw.mp4 --crf=16   (9 s standalone)
// A new speaker: tools/circle_outro_cutout.sh <photo> <name>, then pass props with --props=<file.json>.
import React from "react";
import { Composition, continueRender, delayRender, registerRoot, staticFile } from "remotion";
import { loadFont } from "@remotion/fonts";
import { CircleOutro, GENERAL, GENERAL_FRAMES, OUTRO_FPS, OUTRO_FRAMES, OUTRO_H, OUTRO_W, EXAMPLE, TEASER_FRAMES } from "./circle/CircleOutro";

// Cairo for Arabic (variable 200–1000); Outfit only for Latin, with a unicode-range so it never grabs Arabic.
const LATIN = "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+2074, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD";
const handle = delayRender("fonts");
Promise.all([
  loadFont({ family: "Cairo", url: staticFile("fonts/Cairo-var.ttf"), weight: "200 1000" }),
  loadFont({ family: "Outfit", url: staticFile("fonts/Outfit-500-latin.woff2"), weight: "500", unicodeRange: LATIN }),
  loadFont({ family: "Outfit", url: staticFile("fonts/Outfit-800-latin.woff2"), weight: "800", unicodeRange: LATIN }),
]).then(() => continueRender(handle));

const OutroRoot: React.FC = () => (
  <>
    <Composition id="circle-outro" component={CircleOutro} defaultProps={EXAMPLE} durationInFrames={OUTRO_FRAMES} fps={OUTRO_FPS} width={OUTRO_W} height={OUTRO_H} />
    <Composition id="circle-outro-general" component={CircleOutro} defaultProps={GENERAL} durationInFrames={GENERAL_FRAMES} fps={OUTRO_FPS} width={OUTRO_W} height={OUTRO_H} />
    <Composition id="circle-teaser" component={CircleOutro} defaultProps={EXAMPLE} durationInFrames={TEASER_FRAMES} fps={OUTRO_FPS} width={OUTRO_W} height={OUTRO_H} />
  </>
);
registerRoot(OutroRoot);
