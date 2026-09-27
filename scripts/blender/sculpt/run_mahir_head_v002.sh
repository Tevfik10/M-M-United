#!/usr/bin/env bash
# Art-directed pass Mahir head v002: toepassen -> guardrail-validatie -> renders naast de hero.
# Gebruik: BLENDER=/pad/naar/blender scripts/blender/sculpt/run_mahir_head_v002.sh [iter-naam] [--final]
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BLENDER="${BLENDER:-blender}"
IT="${1:-it1}"
D="$ROOT/characters/mahir/model/sculpt/v002_art_directed"
cd "$ROOT"
BLEND="$D/mahir_head_v002.blend"
"$BLENDER" -b characters/mahir/model/sculpt/v001/mahir_sculpt_head_v001.blend \
  -P scripts/blender/sculpt/art_direct_mahir_head_v002.py -- --out "$BLEND" | grep -E "ART|Error|Traceback" || exit 1
"$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/validate_mahir_sculpt_head.py -- --out "$D/validation" \
  | grep -E "SCULPT_GEOMETRY_RESULT|FAIL|WARNING|Error"
GEO=${PIPESTATUS[0]}
if [ "${2:-}" != "--final" ]; then
  O="$D/iterations/$IT"
  "$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/render_sculpt_head.py -- --out "$O" --prefix "mahir_v002_$IT" \
    --views front three_quarter left --percent 50 --samples 12 | grep -c RENDERED
  "$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/render_sculpt_head.py -- --out "$O" --prefix "mahir_v002_${IT}_clay" \
    --views front three_quarter --percent 50 --samples 12 --clay | grep -c RENDERED
  python3 scripts/analysis_sculpt_compare.py --out "$O/mahir_v002_${IT}_vs_hero.png" --title "v002 $IT" \
    --labels "front,three_quarter,left,clay front,clay three_quarter" \
    "$O/mahir_v002_${IT}_front.png" "$O/mahir_v002_${IT}_three_quarter.png" "$O/mahir_v002_${IT}_left.png" \
    "$O/mahir_v002_${IT}_clay_front.png" "$O/mahir_v002_${IT}_clay_three_quarter.png"
  exit $GEO
fi
R="$D/renders"
"$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/render_sculpt_head.py -- --out "$R" --prefix mahir_head_v002 | grep -c RENDERED
"$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/render_sculpt_head.py -- --out "$R/clay" --prefix mahir_head_v002_clay \
  --views front three_quarter left --clay | grep -c RENDERED
P="$R/mahir_head_v002"; C="$R/clay/mahir_head_v002_clay"
python3 scripts/analysis_sculpt_compare.py --no-hero --out "$D/mahir_head_v002_overview.png" \
  --title "MAHIR head v002 (art-directed) - front / three_quarter / left / right / back" \
  --labels front,three_quarter,left,right,back "${P}_front.png" "${P}_three_quarter.png" "${P}_left.png" "${P}_right.png" "${P}_back.png"
python3 scripts/analysis_sculpt_compare.py --out "$D/mahir_head_v002_vs_hero.png" --title "HERO vs head v002" \
  --labels front,three_quarter,left "${P}_front.png" "${P}_three_quarter.png" "${P}_left.png"
python3 scripts/analysis_sculpt_compare.py --out "$D/mahir_head_v002_clay_vs_hero.png" \
  --title "HERO vs grijze head v002 (zonder kleur/context)" --labels "clay front,clay three_quarter,clay left" \
  "${C}_front.png" "${C}_three_quarter.png" "${C}_left.png"
exit $GEO
