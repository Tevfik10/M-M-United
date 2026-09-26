#!/usr/bin/env bash
# Eén sculpt-pass van Mahir (v001): build -> geometrie-validatie -> snelle renders -> vergelijking met de hero.
# Gebruik: BLENDER=/pad/naar/blender scripts/blender/sculpt/run_mahir_sculpt_pass.sh <pass 1|2|3> [percent]
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BLENDER="${BLENDER:-blender}"
PASS="${1:?pass 1|2|3}"
PCT="${2:-50}"
D="$ROOT/characters/mahir/model/sculpt/v001/passes/pass$PASS"
BLEND="$D/mahir_sculpt_head_v001_pass$PASS.blend"    # werkbestand (niet in git; reproduceerbaar)
mkdir -p "$D"
cd "$ROOT"
"$BLENDER" -b --factory-startup -P scripts/blender/sculpt/sculpt_mahir_head_v001.py -- --pass "$PASS" --out "$BLEND" \
  | grep -E "SCULPT|Error" || exit 1
"$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/validate_mahir_sculpt_head.py -- --out "$D/validation" \
  | grep -E "SCULPT_GEOMETRY_RESULT|FAIL|WARNING|Error"
"$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/render_sculpt_head.py -- --out "$D/renders" \
  --prefix "mahir_sculpt_pass$PASS" --views front three_quarter left --percent "$PCT" --samples 12 | grep -c RENDERED
python3 scripts/analysis_sculpt_compare.py --out "$D/mahir_sculpt_pass${PASS}_vs_hero.png" --title "PASS $PASS" \
  "$D/renders/mahir_sculpt_pass${PASS}_front.png" "$D/renders/mahir_sculpt_pass${PASS}_three_quarter.png" \
  "$D/renders/mahir_sculpt_pass${PASS}_left.png"
