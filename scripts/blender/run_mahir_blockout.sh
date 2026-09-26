#!/usr/bin/env bash
# Volledige, reproduceerbare blockout-pijplijn voor Mahir:
#   1. build (spec + style -> .blend)   2. geometrie-validatie (mesh vs spec, mm)
#   3. orthografische renders            4. overview-sheet
#   5. turnaround-validator op de renders + gemeten landmarks
# Gebruik: BLENDER=/pad/naar/blender scripts/blender/run_mahir_blockout.sh [--preview]
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
BLENDER="${BLENDER:-blender}"
NAME=mahir
D="$ROOT/characters/$NAME/model/blockout"
BLEND="$D/${NAME}_blockout.blend"
cd "$ROOT"

"$BLENDER" -b --factory-startup -P scripts/blender/build_mahir_blockout.py -- --out "$BLEND" | grep -E "BLOCKOUT_SAVED|Error" || exit 1
"$BLENDER" -b "$BLEND" -P scripts/blender/validate_mahir_geometry.py | grep -E "GEOMETRY_RESULT|FAIL|Error"
GEO=${PIPESTATUS[0]}
"$BLENDER" -b "$BLEND" -P scripts/blender/render_blockout.py -- "$@" | grep -cE "RENDERED" | sed 's/^/renders: /'
python3 scripts/blender/make_blockout_overview.py --name "$NAME"

# turnaround-validator: tijdelijke map met de naamgeving die de validator verwacht (symlinks, geen kopieën)
TMP="$(mktemp -d)"; mkdir -p "$TMP/$NAME"
for v in front left right back three_quarter; do
  ln -s "$D/renders/${NAME}_blockout_${v}.png" "$TMP/$NAME/${NAME}_body_${v}.png"
  ln -s "$D/renders/head/${NAME}_blockout_head_${v}.png" "$TMP/$NAME/${NAME}_head_${v}.png"
done
ln -s "$D/validation/${NAME}_landmarks_measured.json" "$TMP/$NAME/${NAME}_landmarks.json"
python3 scripts/turnaround/validate_turnaround.py --characters "$NAME" --final-root "$TMP" \
  --report-root "$D/validation/turnaround"
TA=$?
rm -rf "$TMP"
echo "geometry exit=$GEO  turnaround exit=$TA"
