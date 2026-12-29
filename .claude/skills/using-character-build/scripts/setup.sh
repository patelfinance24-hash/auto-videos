#!/usr/bin/env bash
# One-time setup: Blender as a Python module, the MPFB human generator and the free (CC0) MakeHuman parts library.
# Usage: bash setup.sh          (safe to run again: finished steps are skipped)
# Installs into $CHARBUILD_HOME (default ~/.cache/character-build). Needs about 4 GB of disk, Python 3.13 and ffmpeg.
set -euo pipefail
H="${CHARBUILD_HOME:-$HOME/.cache/character-build}"; mkdir -p "$H/zips"; cd "$H"
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing: install it first"; exit 1; }
PY=$(command -v python3.13 || true)
if [ ! -x venv/bin/python ]; then
  if [ -n "$PY" ]; then "$PY" -m venv venv; elif command -v uv >/dev/null; then uv venv --seed --python 3.13 venv; else echo "Python 3.13 (or uv) is missing"; exit 1; fi
fi
venv/bin/python -c "import bpy,scipy" 2>/dev/null || venv/bin/pip install -q "bpy==5.3.1" numpy scipy pillow
if [ ! -f mpfb/blender_manifest.toml ]; then
  SHA=c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad
  curl -fsSL --retry 3 -o zips/mpfb.zip "https://extensions.blender.org/download/sha256:$SHA/add-on-mpfb-v2.0.18.zip"
  echo "$SHA  zips/mpfb.zip" | sha256sum -c -; mkdir -p mpfb; unzip -qo zips/mpfb.zip -d mpfb
fi
B=https://files.makehumancommunity.org; mkdir -p data
get(){ local n; n=$(basename "$1" .zip); [ -f "zips/$n.done" ] && return; echo "getting $n"; curl -fsSL --retry 3 -o "zips/$n.zip" "$B/$1"; unzip -tq "zips/$n.zip" >/dev/null; unzip -qo "zips/$n.zip" -d data; rm "zips/$n.zip"; touch "zips/$n.done"; }
export -f get; export B
printf '%s\n' asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip functional/faceunits01.zip functional/visemes01.zip functional/visemes02.zip \
  asset_packs/{skins01/skins01,skins02/skins02,skins03/skins03,eyebrows01/eyebrows01,eyelashes01/eyelashes01,system_eye_materials01/system_eye_materials01,suits01/suits01,suits02/suits02,shirts01/shirts01,pants01/pants01,skirts01/skirts01,dress01/dress01,jewelry01/jewelry01}_cc0.zip \
  | xargs -P 4 -I{} bash -c 'get {}'
# link the add-on and its library into Blender's extension folder
X=$(venv/bin/python -c "import bpy;print('EXT='+bpy.utils.user_resource('EXTENSIONS'))" | sed -n 's/^EXT=//p'); mkdir -p "$X/user_default" "$X/.user/user_default/mpfb"
for p in "mpfb:$X/user_default/mpfb" "data:$X/.user/user_default/mpfb/data"; do
  t="${p#*:}"; if [ -e "$t" ] && [ ! -L "$t" ]; then echo "$t already exists and is not a link: left alone"; else ln -sfn "$H/${p%%:*}" "$t"; fi
done
venv/bin/python -c "
import bpy; bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
from bl_ext.user_default.mpfb.services.humanservice import HumanService; print('READY')"
echo "Run the tools with: $H/venv/bin/python"
