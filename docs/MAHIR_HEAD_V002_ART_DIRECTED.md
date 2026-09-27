# Mahir head v002: art-directed pass (Fase 2B.2)

> **Status (2026-09-27):** gestopt op het **beslismoment** uit de opdracht. Na drie korte visuele iteraties is
> duidelijk dat deze omgeving (headless Blender, geen viewport, geen tablet, geen interactieve sculpt) niet geschikt is
> om het haar, en daarmee de herkenbaarheid, op hero-niveau te krijgen. Daarom volgt hieronder (§5) de
> **overdracht voor een handmatige modeling-stap**. Ik ben niet verdergegaan met steeds complexere procedurele scripts.
>
> Niet gewijzigd:
> - spec v1.5.0;
> - oorpositie (33 mm) en haarbreedte (350 mm): gebruikt, maar **nog niet definitief** vastgelegd.

## 1. Wat is gedaan

Startpunt: `characters/mahir/model/sculpt/v001/mahir_sculpt_head_v001.blend`.

Alle vormen staan in `characters/mahir/model/sculpt/v002_art_directed/mahir_head_v002_art.yaml`. Het gaat om de oorcontour, de haarpaden en de sculpt-strokes. Elk punt is met de hand gekozen en naast de hero beoordeeld. Er is geen generator gebruikt.

Het script `scripts/blender/sculpt/art_direct_mahir_head_v002.py` voert die keuzes uit op v001. De runner is `scripts/blender/sculpt/run_mahir_head_v002.sh`.

| Onderdeel | Techniek | Resultaat |
|---|---|---|
| Oren | Handgetekende C-contour (19 punten), gelofte oorschelp met helix-rol, concha, antihelix (alleen achter), tragus, lel, lichte "cup"; oorwortel in de schedel; remesh 0,45 mm | **Grote verbetering.** Leest nu als oor in front en 3/4 in plaats van als schotel. |
| Haar | Schone gelofte haarmassa (haarlijn per az/el) plus 14 losse clumps langs handgeplaatste paden: 3 voorlokken, 4 top, 4 zij, 3 achter | Achterhoofd taps en voorlokken diagonaal. Silhouet **niet** hero: "knot" op de kruin en vleugelachtige zijflappen. |
| Ogen | Corneabolling (2,2 mm), sculpt-strokes voor lidplooi, bovenlid, onderlid en onderplooi; wimperlijn buiten iets dikker | In kleur levendiger (catchlight, lidplooi). In klei blijft het oog een blanco ovaal. |
| Wenkbrauwen | Opnieuw opgebouwd langs de bestaande middellijn, beide uiteinden taps, platter | Geen stompe balk meer. Leest iets fronsend. |
| Neus | Gemaskeerde smooth rond de neusbasis (punt behouden), groef langs de neusvleugels | Iets beter geïntegreerd, maar nog een ronde knop. |
| Mond | Strokes voor boven- en onderlip, mondhoeken en kinplooi; mondlijn opnieuw op de huid; 90 mm behouden | Lippen iets leesbaarder, maar nog vooral een lijn. |

Iteraties (`iterations/it1..it3/`, telkens front, three_quarter, left en klei naast de hero):
- **it1:** oren direct goed. Het haar werd dunne "hoorns" op een gladde kap met een gekartelde haarlijn.
- **it2:** nieuwe gelofte haarmassa met schone haarlijn en brede, dikke clumps. Er ontstond een knot op de kruin, en de zijkanten waren zo smal dat de breedte-guardrail ze 1,7× moest uitrekken. Het achtervolume was 6,9 mm te groot.
- **it3:** zijclumps zelf breed genoeg (uitrekking nog 1,08×), dikkere slapen, achtervolume binnen de spec. Technisch schoon, visueel nog geen hero.

## 2. TECHNICAL VALIDATION

`validation/mahir_sculpt_head_geometry_report.md`: **45 PASS / 0 WARNING / 0 FAIL** (4 INFO).

| Maat | Gemeten | Spec |
|---|---|---|
| Oogopening L/R | 44,33 / 44,32 mm | 44,4 (0,74E) |
| Boven- en onderlid t.o.v. iris | +1,8 / +1,7 mm | 0 tot 2 |
| Zichtbaar wit boven de iris ná de wimperlijn | 0,2 mm | – |
| Wenkbrauw lengte / midden | 78,0 / 48,6 mm | 78 / 47,4 (tol 3) |
| Neuspunt / projectie / breedte | 938,4 / 25,5 / 39,0 mm | 939 / 26 / 39 |
| Mondlijn / breedte | 917,4 / 90,0 mm | 917 / 90 |
| Oor hoogte / onderkant / bovenkant / uitsteek | 78,0 / 33 / 111 / 36,5 mm | 78 / 28–52 / 106–130 / 36 |
| Haar top / breedte / volume top / volume achter | 1,175 m / 0,350 m / 57,2 / 27,5 mm | 1,175 / 0,34–0,36 / 57,2 / 26 (tol 3) |
| Laagste voorlok | 1,0644 m | wenkbrauw + 0,10 H = 1,0644 |
| Oren vrij van haar | 0 | 0 |

De gezichtsbasis is ongewijzigd ten opzichte van v001: kin, schedeltop, breedtes en wangband zijn allemaal PASS.

## 3. VISUAL LIKENESS

| Onderdeel | Oordeel | Toelichting |
|---|---|---|
| Face silhouette | PASS | Rond kindergezicht, zachte kaak en kin. |
| Cheeks | PASS | Vol, vloeiend. |
| Eyes | WARNING | In kleur: cornea met catchlight, lidplooi, wimperlijn. In klei nog een blanco ovaal zonder leesbare iris. |
| Gaze | WARNING | Vriendelijker dan v001, maar nog niet de zelfverzekerde, levendige hero-blik (die zit ook in de lichte lidsluiting en de wenkbrauwexpressie). |
| Brows | WARNING | Taps, maar de binnenkant leest licht fronsend. De hero-wenkbrauwen staan hoger in de boog. |
| Nose | WARNING | Beter ingebed, maar nog een ronde knop die als bal leest. |
| Mouth | WARNING | Leesbaarder, maar vooral een lijn. 90 mm oogt lang in neutrale rust (zie §4). |
| Ears front | PASS | C-vorm, rol en kom zijn leesbaar. |
| Ears 3/4 | PASS | Duidelijk oor met helix en concha. |
| Hair front | WARNING | Drie diagonale ponylokken aanwezig. De rest van het silhouet (knot plus zijflappen) wijkt af. |
| Hair 3/4 | FAIL | Leest als een stapel lokken op de kruin met een vleugel opzij, niet als de brede, warrige hero-massa. |
| Hair side | WARNING | Volume omhoog en naar achteren, oren vrij. Clumps liggen nog "gestapeld". |
| Hair back | WARNING | Taps naar de nek (verbeterd). Oogt nog glad en helmachtig. |
| Child look | PASS | Duidelijk ±6 jaar. |
| Mahir identity | FAIL | Zonder kleur niet herkenbaar als Mahir. |
| Overall likeness | FAIL | Het haar, de belangrijkste identiteitsdrager, staat te ver van de hero. |

**"Zou iemand die de hero-Mahir kent deze grijze 3D-head zonder naam of rode kleding als hetzelfde character herkennen?"**

**Nee.** De proporties, het ronde gezicht en de oren kloppen nu, maar zonder kleur ontbreken de herkenningspunten:
- het brede, warrige hero-kapsel met de grote golf;
- ogen die in klei als oog lezen (iris, lidsluiting);
- de wenkbrauwexpressie.

## 4. Mogelijke toekomstige spec-correctie (niet toegepast)

- **Mondbreedte 90 mm (1,5E):** als gesloten, neutrale lijn oogt de mond zichtbaar lang naast de hero. In de hero is de mond een glimlach en de mondhoeken liggen ongeveer op de binnenkant van de irissen. Voorstel om na de handmatige pass te meten: ongeveer 1,25–1,35E (75–81 mm) in neutrale rust, met de 90 mm als glimlach-breedte. **Niet gewijzigd.**
- **Oorpositie 33 mm en haarbreedte 350 mm:** blijven voorlopig. Beslissen na visuele goedkeuring van de handmatige pass.

## 5. Overdracht: handmatige modeling-stap (beslismoment)

### 5.1 Onderdelen die interactief gemodelleerd moeten worden

1. **Haar (hoogste prioriteit):**
   - het hele kapsel als 8–14 grote clumps rond een brede, warrige basis-massa;
   - de grote golf omhoog naar Mahirs rechterkant;
   - drie diagonale ponylokken;
   - korte brede zijclumps die naar buiten flikken (breedte 0,34–0,36 m);
   - kort, taps achterhoofd;
   - bewust asymmetrisch.
2. **Ogen (vorm, geen maten):**
   - bovenlid-sluiting en lidplooi zodat de blik zelfverzekerd leest;
   - de iris leesbaar in klei (iets holle iris onder een cornea, of een duidelijke limbus-rand);
   - ooghoeken.
3. **Wenkbrauwen:** expressie (hogere boog, minder frons), taps.
4. **Neus en mond:**
   - de neusknop laten overlopen in de brug en wangen;
   - boven- en onderlip en mondhoeken als vorm.
5. **Oren (fine-tune):** de nieuwe v002-oren zijn een goed startpunt. Alleen de helix-rol en de overgang naar het hoofd bijwerken.

### 5.2 Blender-tools

| Onderdeel | Tools |
|---|---|
| Haar | **Curves met bevel (custom profile/taper-curve)** per clump, of **Sculpt Mode** op losse clump-meshes: Draw, Clay Strips, Snake Hook, Crease, Pinch, Smooth, Grab; dynotopo of remesh (1,0–1,5 mm). Eindig met remesh/smooth voor een schone mesh. |
| Ogen, lippen, neus, wenkbrauwen | **Sculpt Mode** op `MAHIR_SKIN` met X-symmetrie: Crease (lidplooi, lipnaad), Inflate/Blob (lippen, oogleden), Smooth, Grab, **Mask** (bescherm de oogopening en de irisrand). |
| Iris/cornea | Edit Mode: iris iets hol, cornea-dome erboven (bestaat al als `MAHIR_CORNEA_L/R`). |
| Oren | Sculpt Mode (Grab, Crease, Inflate) op `MAHIR_EAR_L`, daarna spiegelen naar `MAHIR_EAR_R` (Mirror-modifier of Symmetrize). |
| Controle | Camera's `CAM_HEAD_*` (orthografisch, zelfde rig als de renders), referentie-afbeelding van de hero als Image Empty naast het model. |

### 5.3 Startbestanden

| Bestand | Rol |
|---|---|
| `characters/mahir/model/sculpt/v002_art_directed/mahir_head_v002.blend` | **startpunt** (gezicht, nieuwe oren, cornea, wenkbrauwen, haar-opzet) |
| `characters/mahir/model/sculpt/v001/mahir_sculpt_head_v001.blend` | terugvalversie van de huid |
| `characters/_reference/mm_character_sheet_v001.png` | hero-reference (visuele source of truth) |
| `characters/mahir/model/sculpt/v002_art_directed/mahir_head_v002_art.yaml` | posities en paden van de huidige clumps (als schets) |
| `characters/mahir/modeling_spec.yaml` v1.5.0 | gelockte maten |

### 5.4 Bewaken (guardrail: `validate_mahir_sculpt_head.py`)

Draai na elke sculpt-sessie:

```bash
blender -b <bestand>.blend -P scripts/blender/sculpt/validate_mahir_sculpt_head.py -- --out <map>
```

De validator vereist dat de objectnamen en de `mm_part`-properties behouden blijven.

| Onderdeel | Te bewaken |
|---|---|
| Kop | Kin 0,858, schedeltop 1,118, H 0,260, hoofdbreedte 0,226 (zonder oren) en 0,299 (met oren), kinbreedte 0,091, diepte neuspunt tot achterhoofd 0,265 m. |
| Ogen | Ooglijn 0,982; oogbreedte E 60 mm; oogafstand 60 mm; iris 0,68E. **Zichtbare opening 0,74E = 44,4 mm**; bovenlid 0 tot 2 mm boven de iris (max 5% overlap); onderlid 0 tot 2 mm onder de iris. |
| Wenkbrauwen | Lengte 78 mm; midden 0,79E boven de ooglijn (tol 3 mm); dikte max 0,30E. |
| Neus | Punt 0,939; projectie 26 mm; breedte 39 mm. |
| Mond | Lijn 0,917; breedte 90 mm (tot een eventuele spec-besluit, §4). |
| Oren | Hoogte 78 mm; onderkant 0,028–0,052 en bovenkant 0,106–0,130 m boven de kin (**voorlopig 0,033**); uitsteek 36 mm; hoek 30°; vrij van haar. |
| Haar | Top 1,175; breedte **0,34–0,36 m (voorlopig 0,350)**; volume achter 26 mm (±3); laagste voorlok = wenkbrauw-bovenkant + 0,10 H (1,0644 m); duidelijk breder dan de oren. |
| Buiten scope | Nek/lichaam niet aanpassen. |

### 5.5 Wat de modeler moet opleveren

1. `characters/mahir/model/sculpt/v003_manual/mahir_head_v003.blend`, met dezelfde objectnamen en `mm_part`:
   - `MAHIR_SKIN` (head_skin);
   - `MAHIR_EAR_L/R`, `MAHIR_BROW_L/R`, `MAHIR_EYE_*`, `MAHIR_IRIS_*`, `MAHIR_CORNEA_*`, `MAHIR_LASH_LINE_*`, `MAHIR_MOUTH`;
   - haar-objecten met `mm_part` `hair_*`; voorlokken als `hair_forelock`.
2. Geen modifiers die maten veranderen bij evaluatie, of die expliciet toegepast. Meshes schoon (manifold waar mogelijk), bestandsgrootte ≤ ±15 MB.
3. Validator **0 FAIL**.
4. Renders via `scripts/blender/sculpt/render_sculpt_head.py`: 5 views plus klei (front, three_quarter, left), en de vergelijkingsbladen via `scripts/analysis_sculpt_compare.py`.
5. Klei-test: een kenner van de hero herkent Mahir **zonder kleur**.
6. Een korte notitie met de gekozen oorpositie en haarbreedte (voor het latere spec-besluit) en een oordeel over de mondbreedte.

## 6. Bestanden

| Pad | Inhoud |
|---|---|
| `characters/mahir/model/sculpt/v002_art_directed/mahir_head_v002.blend` | eindstand van deze pass |
| `.../mahir_head_v002_art.yaml` | handgeplaatste vormen |
| `.../iterations/it1..it3/` | iteratie-renders en vergelijkingen |
| `.../renders/` + `renders/clay/` | front, three_quarter, left, right, back + klei front, three_quarter, left |
| `.../mahir_head_v002_{overview,vs_hero,clay_vs_hero}.png` | eindbladen |
| `.../validation/` | guardrail-rapport |
| `scripts/blender/sculpt/art_direct_mahir_head_v002.py`, `run_mahir_head_v002.sh` | uitvoering |

Geen body, retopologie, rigging, Malik of animatie.
