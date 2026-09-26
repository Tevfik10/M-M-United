#!/usr/bin/env bash
# Volledige, reproduceerbare sculpt-pijplijn Mahir v001 (alleen hoofd):
#   1. PASS 1/2/3 elk: build -> validatie -> snelle renders -> vergelijking met de hero (passes/passN/)
#   2. eindversie (= pass 3) -> mahir_sculpt_head_v001.blend
#   3. eindvalidatie, 5 kleur-renders + 3 klei-renders, overview en hero-vergelijking
# Gebruik: BLENDER=/pad/naar/blender scripts/blender/sculpt/run_mahir_sculpt.sh
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
BLENDER="${BLENDER:-blender}"
D="$ROOT/characters/mahir/model/sculpt/v001"
cd "$ROOT"
for p in 1 2 3; do scripts/blender/sculpt/run_mahir_sculpt_pass.sh "$p"; done
BLEND="$D/mahir_sculpt_head_v001.blend"
"$BLENDER" -b --factory-startup -P scripts/blender/sculpt/sculpt_mahir_head_v001.py -- --pass 3 --out "$BLEND" \
  | grep -E "SCULPT|Error" || exit 1
"$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/validate_mahir_sculpt_head.py -- --out "$D/validation" \
  | grep -E "SCULPT_GEOMETRY_RESULT|FAIL|WARNING|Error"
GEO=${PIPESTATUS[0]}
"$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/render_sculpt_head.py -- --out "$D/renders" \
  --prefix mahir_sculpt_head_v001 | grep -c RENDERED
"$BLENDER" -b "$BLEND" -P scripts/blender/sculpt/render_sculpt_head.py -- --out "$D/renders/clay" \
  --prefix mahir_sculpt_head_v001_clay --views front three_quarter left --clay | grep -c RENDERED
R="$D/renders/mahir_sculpt_head_v001"
python3 scripts/analysis_sculpt_compare.py --no-hero --out "$D/mahir_sculpt_head_v001_overview.png" \
  --title "MAHIR sculpt head v001 (spec v1.5.0) - front / three_quarter / left / right / back" \
  --labels front,three_quarter,left,right,back "${R}_front.png" "${R}_three_quarter.png" "${R}_left.png" "${R}_right.png" "${R}_back.png"
python3 scripts/analysis_sculpt_compare.py --out "$D/mahir_sculpt_head_v001_vs_hero.png" \
  --title "HERO vs sculpt head v001" --labels front,three_quarter,left "${R}_front.png" "${R}_three_quarter.png" "${R}_left.png"
C="$D/renders/clay/mahir_sculpt_head_v001_clay"
python3 scripts/analysis_sculpt_compare.py --out "$D/mahir_sculpt_head_v001_clay_vs_hero.png" \
  --title "HERO vs grijze sculpt (zonder kleur/context)" --labels "clay front,clay three_quarter,clay left" \
  "${C}_front.png" "${C}_three_quarter.png" "${C}_left.png"
echo "sculpt geometry exit=$GEO"
