// Peak Circle #4 yapping-style shorts entry (26 Nov 2026).
//   npx remotion render src/index-circle-yap.tsx yap-test out/circle4-yap/yap-test.mp4 --crf=16
import React from "react";
import { Composition, continueRender, delayRender, registerRoot, staticFile } from "remotion";
import { loadFont } from "@remotion/fonts";
import { FPS } from "./circle/mixed";
import { CircleYap, YAPS, yapFrames } from "./circle/CircleYap";

const LATIN = "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+2074, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD";
const handle = delayRender("fonts");
Promise.all([
  loadFont({ family: "Cairo", url: staticFile("fonts/Cairo-var.ttf"), weight: "200 1000" }),
  loadFont({ family: "Outfit", url: staticFile("fonts/Outfit-500-latin.woff2"), weight: "500", unicodeRange: LATIN }),
  loadFont({ family: "Outfit", url: staticFile("fonts/Outfit-800-latin.woff2"), weight: "800", unicodeRange: LATIN }),
]).then(() => continueRender(handle));

const YapRoot: React.FC = () => (
  <>
    {YAPS.map((y) => (
      <Composition key={y.id} id={y.id} component={CircleYap} defaultProps={{ id: y.id }} durationInFrames={yapFrames(y)} fps={FPS} width={1080} height={1920} />
    ))}
  </>
);
registerRoot(YapRoot);
