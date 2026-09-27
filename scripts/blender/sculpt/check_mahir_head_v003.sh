#!/usr/bin/env bash
# Controle van de handmatige v003-head: guardrail-validator + alle renders + vergelijkingsbladen.
# Gebruik: BLENDER=/pad/naar/blender scripts/blender/sculpt/check_mahir_head_v003.sh [pad/naar/mahir_head_v003.blend]
# Exit code = die van de validator (0 = geen FAIL).
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BLENDER="${BLENDER:-blender}"
D="$ROOT/characters/mahir/model/sculpt/v003_manual"
BLEND="${1:-$D/mahir_head_v003.blend}"
cd "$ROOT"
[ -f "$BLEND" ] || { echo "ontbreekt: $BLEND"; exit 2; }
"$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/validate_mahir_sculpt_head.py -- --out "$D/validation" \
  | grep -E "SCULPT_GEOMETRY_RESULT|FAIL|WARNING|Error"
GEO=${PIPESTATUS[0]}
R="$D/renders"
"$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/render_sculpt_head.py -- --out "$R" --prefix mahir_head_v003 | grep -c RENDERED
"$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/render_sculpt_head.py -- --out "$R/clay" --prefix mahir_head_v003_clay \
  --views front three_quarter left --clay | grep -c RENDERED
P="$R/mahir_head_v003"; C="$R/clay/mahir_head_v003_clay"
python3 scripts/analysis_sculpt_compare.py --no-hero --out "$D/mahir_head_v003_overview.png" \
  --title "MAHIR head v003 (manual) - front / three_quarter / left / right / back" \
  --labels front,three_quarter,left,right,back "${P}_front.png" "${P}_three_quarter.png" "${P}_left.png" "${P}_right.png" "${P}_back.png"
python3 scripts/analysis_sculpt_compare.py --out "$D/mahir_head_v003_vs_hero.png" --title "HERO vs head v003" \
  --labels front,three_quarter,left "${P}_front.png" "${P}_three_quarter.png" "${P}_left.png"
python3 scripts/analysis_sculpt_compare.py --out "$D/mahir_head_v003_clay_vs_hero.png" \
  --title "ACCEPTATIETEST: hero vs grijze head v003" --labels "clay front,clay three_quarter,clay left" \
  "${C}_front.png" "${C}_three_quarter.png" "${C}_left.png"
echo "validator exit=$GEO (0 = geen FAIL)"
exit $GEO
