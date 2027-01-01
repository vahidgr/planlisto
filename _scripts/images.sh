#!/bin/sh
# Writes <locale>/images/*.webp from the app's captured screens (see iWorkspace/appstore/README.md).
# Needs ffmpeg and cwebp. Usage: _scripts/images.sh [path to appstore/screenshots/raw]
set -eu
cd "$(dirname "$0")/.."
raw=${1:-../iWorkspace/appstore/screenshots/raw}
temporary=$(mktemp -d); trap 'rm -rf "$temporary"' EXIT
write() { # locale device screen width
  mkdir -p "$1/images"
  # ffmpeg turns iPad captures upright; cwebp would not.
  ffmpeg -v error -y -i "$raw/$2/$1/$3.png" -vf "scale=$4:-2:flags=lanczos" "$temporary/screen.png"
  cwebp -quiet -q 82 -m 6 -sharp_yuv -metadata none "$temporary/screen.png" -o "$1/images/$2-$3.webp"
}
for folder in "$raw"/iphone/*/; do
  locale=$(basename "$folder")
  for screen in projects items item people deadline; do write "$locale" iphone "$screen" 820; done
  write "$locale" ipad items 2000
  write "$locale" mac items 2000
done
