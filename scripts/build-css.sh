#!/usr/bin/env bash
# Rebuilds /assets/tailwind.css (compiled, minified Tailwind) from every HTML page.
# Run from anywhere after adding or changing Tailwind classes, then commit the result:
#   bash scripts/build-css.sh
# Check only (changes nothing; exits 1 if the committed file is out of date):
#   bash scripts/build-css.sh --check
# Vercel also runs the rebuild on every deploy (vercel.json → buildCommand), so a
# forgotten rebuild can't ship an unstyled page. Commit the rebuilt file anyway.
# Pinned to Tailwind 3.4.17, the version the Play CDN served before the switch.
set -euo pipefail
cd "$(dirname "$0")/.."
build() {
  npx --yes tailwindcss@3.4.17 \
    -c scripts/tailwind/tailwind.config.js \
    -i scripts/tailwind/input.css \
    -o "$1" --minify
}
if [[ "${1:-}" == "--check" ]]; then
  tmp="$(mktemp)"
  trap 'rm -f "$tmp"' EXIT
  build "$tmp" 2>/dev/null
  if cmp -s "$tmp" assets/tailwind.css; then
    echo "assets/tailwind.css is up to date."
  else
    echo "assets/tailwind.css is out of date. Run: bash scripts/build-css.sh, then commit assets/tailwind.css."
    exit 1
  fi
else
  build assets/tailwind.css
fi
