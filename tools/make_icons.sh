#!/bin/sh
# Regenerate raster icons and the social card from the SVG sources. Needs rsvg-convert (brew install librsvg) and Pillow.
set -e
cd "$(dirname "$0")/.."
rsvg-convert -w 180 -h 180 tools/icon.svg -o public/apple-touch-icon.png
rsvg-convert -w 192 -h 192 tools/icon.svg -o public/icon-192.png
rsvg-convert -w 512 -h 512 tools/icon.svg -o public/icon-512.png
rsvg-convert -w 1200 -h 630 tools/og.svg -o public/og.png
T=$(mktemp).png; rsvg-convert -w 64 -h 64 public/favicon.svg -o "$T"
python3 -c "from PIL import Image; Image.open('$T').save('public/favicon.ico', sizes=[(16,16),(32,32),(48,48)])"
