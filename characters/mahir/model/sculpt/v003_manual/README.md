# Mahir: manual head modeling v003 (overdracht aan de modeler)

**Status:** klaargezet, nog niet gemodelleerd. Deze stap vraagt interactief Blender (viewport, sculpt-brushes, de hero ernaast)
en wordt uitgevoerd door een menselijke modeler. Achtergrond: `docs/MAHIR_HEAD_V002_ART_DIRECTED.md` §5.

| Wat | Pad |
|---|---|
| Startbestand | `characters/mahir/model/sculpt/v002_art_directed/mahir_head_v002.blend` |
| Visuele target | `characters/_reference/mm_character_sheet_v001.png` (hero-Mahir) |
| Rechtgezette hero-crop | `reference/mahir_hero_head_upright.png` |
| Technische basis | `characters/mahir/modeling_spec.yaml` v1.5.0 (gelockt) |
| Oplevering | `characters/mahir/model/sculpt/v003_manual/mahir_head_v003.blend` |

## 1. Starten (Blender 4.2 LTS)

1. Open `mahir_head_v002.blend`.
2. Scripting-tab: open en draai `scripts/blender/sculpt/setup_modeler_reference.py`. Dat doet het volgende:
   - de hero komt als image-empty `REF_HERO_FRONT` links naast het hoofd, op schaal (kin en ooglijn uitgelijnd);
   - het beeld is verborgen in renders en niet selecteerbaar.
3. **Save As** `characters/mahir/model/sculpt/v003_manual/mahir_head_v003.blend` en werk in dat bestand.
4. Werk steeds in deze volgorde: **front → three-quarter → side**, daarna controle in klei (Viewport Shading → Solid, grijs).
   Gebruik de orthografische camera's `CAM_HEAD_FRONT`, `CAM_HEAD_THREE_QUARTER` en `CAM_HEAD_LEFT`.

## 2. Opdracht (samengevat uit de brief)

**Niet opnieuw vanaf nul modelleren.** Doel: naast de hero moet dit hetzelfde character lezen.

| Prioriteit | Onderdeel | Doel | Tools |
|---|---|---|---|
| 1 | **Haar** | Silhouet opnieuw, met de hero continu ernaast (zie de lijsten hieronder). | Sculpt Mode (Clay Strips, Snake Hook, Grab, Crease, Smooth) op de haar-meshes; of curves met bevel/taper, daarna naar mesh. |
| 2 | **Ogen** | In klei leesbaar: oogbol, bovenlid, onderlid, ooghoek, cornea, subtiele lidplooi. Blik vriendelijk, energiek en zelfverzekerd; niet fronsend, starend of slaperig. | Sculpt Mode op `MAHIR_SKIN` met X-symmetrie. **Mask** over de oogopening-randen (gelockt). Edit Mode voor `MAHIR_CORNEA_*` en `MAHIR_IRIS_*`. |
| 3 | **Wenkbrauwen** | Alleen vorm en expressie: zachte boog, taps uiteinde, geen frons. Maat en positie blijven. | Edit/Sculpt op `MAHIR_BROW_L/R`. |
| 4 | **Neus / mond** | Neus zachter ingebed. Lipvorm natuurlijker en leesbaarder. **Mond blijft 90 mm.** | Sculpt Mode (Smooth, Inflate, Crease) op `MAHIR_SKIN`; mondlijn `MAHIR_MOUTH`. |
| – | **Oren** | Alleen kleine artistieke correcties. De C-vorm en de positie blijven de basis; 78 mm. | Sculpt Mode op `MAHIR_EAR_L`, daarna spiegelen naar `MAHIR_EAR_R`. |

Het haar moet deze hero-kenmerken krijgen:
- een brede, warrige massa;
- een grote zachte golf;
- een asymmetrische verdeling;
- 2–3 brede diagonale voorlokken;
- volume omhoog en naar achteren;
- duidelijke zijmassa, met de oren vrij;
- een kort, taps achterhoofd.

Verwijderen:
- het knot-effect op de kruin;
- de zijflappen;
- het dakpanpatroon;
- regelmatige clumps;
- symmetrie.

Het aantal clumps doet er niet toe; het **silhouet** wel.

## 3. Niet wijzigen

- Face landmarks, hoofdafmetingen, oogbreedte, oogafstand, ooglijn, irisgrootte, kin, wangbreedte, oorhoogte en totale hoogte.
- **Objectnamen en `mm_part`-metadata.** De validator leest daarop. Nieuwe haar-objecten krijgen `mm_part` `hair_*`; voorlokken `hair_forelock`.
- Nek en lichaam.
- Mondbreedte (90 mm). Als die daarna nog aantoonbaar te lang oogt, **rapporteer** dat. Niet aanpassen.

Guardrails (validator, 0 FAIL vereist):

| Onderdeel | Guardrail |
|---|---|
| Oogopening | 0,74E = 44,4 mm |
| Bovenlid / onderlid | 0 tot 2 mm t.o.v. de iris |
| Wenkbrauw | lengte 78 mm, midden 47,4 mm boven de ooglijn (±3) |
| Neus | punt 0,939 m, projectie 26 mm, breedte 39 mm |
| Mond | lijn 0,917 m, breedte 90 mm |
| Oren | 78 mm hoog, onderkant 0,028–0,052 m boven de kin (**voorlopig 0,033**), uitsteek 36 mm, vrij van haar |
| Haar | top 1,175 m, breedte **0,34–0,36 m (voorlopig 0,350)**, volume achter 26 ± 3 mm, laagste voorlok 1,0644 m, breder dan de oren |

Tip: zet in Blender een Mask op de oogranden, de mondlijn en het neuspunt voordat je gaat sculpten.

## 4. Controle en oplevering

Na het opslaan van `mahir_head_v003.blend`:

```bash
BLENDER=/pad/naar/blender scripts/blender/sculpt/check_mahir_head_v003.sh
```

Dat maakt in deze map:
- `validation/` (vereist: **0 FAIL**);
- `renders/`: front, three_quarter, left, right, back;
- `renders/clay/`: front, three_quarter, left;
- `mahir_head_v003_overview.png`, `mahir_head_v003_vs_hero.png` en `mahir_head_v003_clay_vs_hero.png`.

Lever daarnaast een korte notitie met:
- de gekozen oorpositie en haarbreedte (voor het latere spec-besluit);
- een oordeel over de mondbreedte.

## 5. Acceptatietest

Laat iemand **alleen** `mahir_head_v003_clay_vs_hero.png` zien: de hero-Mahir naast de grijze v003-head.

> **"Is dit duidelijk hetzelfde character?"**

Pas bij een overtuigend **JA** is Mahir head **ready for lock**. Daarna worden de oorpositie en de haarbreedte definitief in de spec vastgelegd.
