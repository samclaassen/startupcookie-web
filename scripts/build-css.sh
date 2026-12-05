#!/usr/bin/env bash
# Rebuilds /assets/tailwind.css (compiled, minified Tailwind) from every HTML page.
# Run from anywhere after adding or changing Tailwind classes, then commit the result:
#   bash scripts/build-css.sh
# Pinned to Tailwind 3.4.17, the version the Play CDN served before the switch.
set -euo pipefail
cd "$(dirname "$0")/.."
npx --yes tailwindcss@3.4.17 \
  -c scripts/tailwind/tailwind.config.js \
  -i scripts/tailwind/input.css \
  -o assets/tailwind.css --minify
