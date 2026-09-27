# M&M United: Mahir & Malik 3D-animatieserie

Blender/bpy-productiepipeline voor een YouTube-serie rond Mahir en Malik.

**Status:** modeling spec v1.2.0 (v1.0-proporties gelockt) · turnaround-templates en validator gereed ·
Mahir: face-spec v1.5.0 (gelockt) · base mesh v003.5 · sculpt head v001 + art-directed head v002 · v003 = handmatige modeling (klaargezet, zie `characters/mahir/model/sculpt/v003_manual/README.md`).

| Document | Inhoud |
|---|---|
| [`docs/FASE1_TECHNISCH_PLAN.md`](docs/FASE1_TECHNISCH_PLAN.md) | technisch plan, analyse character sheet |
| [`docs/MODELING_TURNAROUND_SPEC.md`](docs/MODELING_TURNAROUND_SPEC.md) | maatvoering en turnaround-eisen |
| [`docs/TURNAROUND_TEMPLATES.md`](docs/TURNAROUND_TEMPLATES.md) | templates genereren en turnarounds valideren |
| [`docs/MAHIR_BLOCKOUT.md`](docs/MAHIR_BLOCKOUT.md) | parametrisch Blender-blockout van Mahir: bouwen, renderen, valideren |
| [`docs/MAHIR_FACE_SPEC_RECALIBRATION.md`](docs/MAHIR_FACE_SPEC_RECALIBRATION.md) | face-recalibratie naar de hero (spec v1.5.0) |
| [`docs/MAHIR_SCULPT_V001.md`](docs/MAHIR_SCULPT_V001.md) | sculpt head v001: passes, validatie, beoordeling |
| [`docs/MAHIR_HEAD_V002_ART_DIRECTED.md`](docs/MAHIR_HEAD_V002_ART_DIRECTED.md) | art-directed head v002 + overdracht handmatige modeling |

Source of truth: `characters/<naam>/modeling_spec.yaml` (maten) en
`characters/_reference/mm_character_sheet_v001.png` (visuele identiteit).

```bash
pip install -r scripts/turnaround/requirements.txt
python3 scripts/turnaround/generate_templates.py --check   # templates reproduceerbaar?
python3 scripts/turnaround/validate_turnaround.py          # definitieve turnaround valideren
python3 -m unittest tests.test_turnaround -v
BLENDER=/pad/naar/blender scripts/blender/run_mahir_blockout.sh   # Mahir-blockout (Blender 4.2 LTS)
BLENDER=/pad/naar/blender scripts/blender/sculpt/run_mahir_sculpt.sh   # Mahir sculpt head v001
python3 -m unittest tests.test_sculpt -v
```
