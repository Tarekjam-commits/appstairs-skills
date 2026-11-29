#!/bin/bash
# Cut a speaker's photo out of its background for the Peak Circle outro (src/circle/CircleOutro.tsx).
#   tools/circle_outro_cutout.sh <photo.jpg> <name>   →  public/circle-outro/<name>-cut.png (1200 px wide, alpha)
# Use a camera-facing portrait, head and shoulders, lit from the sides. Then set `cutout` in the outro's props.
set -e
cd "$(dirname "$0")/.."
swift tools/talk/personmask.swift "$1" /tmp/circle_outro_mask.png
ffmpeg -v error -y -i "$1" -i /tmp/circle_outro_mask.png -filter_complex "[1]format=gray,gblur=sigma=1.2[m];[0][m]alphamerge,scale=1200:-1" "public/circle-outro/$2-cut.png"
echo "public/circle-outro/$2-cut.png"
