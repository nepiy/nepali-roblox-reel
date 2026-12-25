#!/bin/bash
# Installs everything the reels need on a Mac with Apple silicon.  No password, no Homebrew; nothing already on the Mac is changed.
# All of it goes into ~/.nepali-reel (delete that folder to remove it again).  Safe to run twice: finished steps are skipped.
#   bash setup.sh --check     only show what is missing
#   bash setup.sh             download and install it (about 0.6 GB)
# BLENDER_DMG=/path/file.dmg uses a Blender file you already downloaded.
set -euo pipefail
H="$HOME/.nepali-reel"; ENGINE="$(cd "$(dirname "$0")/../engine" && pwd)"; PY="$H/py/bin/python"
BV=5.3.1; BSUM=06033f8b57a87dc29cd93ad0046cb9b8aabfdcc7f03414bf31d652670da7288f; BURL="https://download.blender.org/release/Blender5.3/blender-$BV-macos-arm64.dmg"
PKGS="numpy==2.5.5 scipy==1.18.1 pillow==13.0.0 uharfbuzz==0.57.0 freetype-py==2.5.1 imageio-ffmpeg==0.8.2"
say(){ printf '%s\n' "$*"; }
[ "$(uname -s)" = Darwin ] || { say "This script is for Macs. On Windows use setup.ps1."; exit 1; }
[ "$(uname -m)" = arm64 ] || { say "Blender 5 only runs on Macs with Apple silicon (M1 or newer). This Mac has an Intel chip."; exit 1; }
good_blender(){ [ -x "$1" ] && "$1" -v 2>/dev/null | head -1 | awk '{split($2,v,"."); exit !(v[1]==5 && v[2]>=3)}'; }
blender_path(){ local b; for b in "$H/Blender.app" /Applications/Blender.app "$HOME/Applications/Blender.app"; do good_blender "$b/Contents/MacOS/Blender" && { echo "$b/Contents/MacOS/Blender"; return 0; }; done; return 1; }
uv_path(){ if [ -x "$H/bin/uv" ]; then echo "$H/bin/uv"; else command -v uv; fi; }
have_py(){ [ -x "$PY" ] && "$PY" -c 'import numpy,scipy,PIL,uharfbuzz,freetype,imageio_ffmpeg' 2>/dev/null; }
have_ff(){ [ -x "$H/bin/ffmpeg" ] && "$H/bin/ffmpeg" -version >/dev/null 2>&1; }
if [ "${1:-}" = --check ]; then
  blender_path >/dev/null && say "ok       Blender: $(blender_path)" || say "MISSING  Blender $BV (about 360 MB)"
  have_py && say "ok       Python and its packages" || say "MISSING  Python and its packages (about 150 MB)"
  have_ff && say "ok       ffmpeg" || say "MISSING  ffmpeg (comes with the Python packages)"
  exit 0
fi
free=$(df -g "$HOME" | awk 'NR==2{print $4}'); [ "$free" -ge 5 ] || { say "Only $free GB free. Please free up at least 5 GB first."; exit 1; }
mkdir -p "$H/bin"; export UV_PYTHON_INSTALL_DIR="$H/python" UV_NO_CACHE=1 UV_PYTHON_PREFERENCE=only-managed
if have_py; then say "1/3 Python: already there"; else
  say "1/3 Python and its packages..."
  uv_path >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | env UV_UNMANAGED_INSTALL="$H/bin" sh
  U="$(uv_path)"; "$U" venv --quiet --allow-existing --python 3.13 "$H/py"; "$U" pip install --quiet --python "$PY" $PKGS
fi
if have_ff; then say "2/3 ffmpeg: already there"; else say "2/3 ffmpeg..."; ln -sf "$("$PY" -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())')" "$H/bin/ffmpeg"; fi
if blender_path >/dev/null; then say "3/3 Blender: already there"; else
  D="${BLENDER_DMG:-$H/blender.dmg}"; [ -n "${BLENDER_DMG:-}" ] || { say "3/3 Blender $BV (about 360 MB, a few minutes)..."; curl -fL --retry 3 -C - --progress-bar -o "$D" "$BURL"; }
  [ "$(shasum -a 256 "$D" | cut -d' ' -f1)" = "$BSUM" ] || { [ -n "${BLENDER_DMG:-}" ] || rm -f "$D"; say "The Blender file does not match Blender's own checksum, so it was not installed. Run this again."; exit 1; }
  M="$(mktemp -d)"; hdiutil attach -quiet -nobrowse -readonly -mountpoint "$M" "$D"; trap 'hdiutil detach -quiet "$M" 2>/dev/null || true' EXIT; ditto "$M/Blender.app" "$H/Blender.app"; [ -n "${BLENDER_DMG:-}" ] || rm -f "$D"
fi
printf '#!/bin/bash\n# Uses the reel.py of the folder you are in, otherwise the one in the skill.\nE="%s"; [ -f ./reel.py ] && E="$PWD"\nexec "%s" "$E/reel.py" "$@"\n' "$ENGINE" "$PY" > "$H/bin/reel"; chmod +x "$H/bin/reel"
"$H/bin/reel" doctor && say "Start a reel with:  ~/.nepali-reel/bin/reel new ~/my-reel"
