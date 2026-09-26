# Mahir: parametrisch 3D-blockout (Fase 2A)

> **Status:** v003 = TECHNICAL BLOCKOUT BASE (§8.3). **v003.5** = technische check van face-spec v1.5.0 (§8.4).
> Geen v004 met deze parametrische aanpak; de volgende fase is een echte sculpt/modeling pass.
> Dit is **niet** het definitieve character model:
> geen sculpt, kleding, textures of rig. Het blockout controleert de geometrie van `modeling_spec.yaml` in 3D.

## 1. Rollen: strikt gescheiden

| Rol | Bron | Mag bepalen |
|---|---|---|
| **GEOMETRIC TRUTH** | `characters/mahir/modeling_spec.yaml` (v1.2.0) | alle maten, hoogtes, breedtes, oren, handen, schoenen, kleuren |
| **VISUAL IDENTITY TRUTH** | `characters/_reference/mm_character_sheet_v001.png` + goedgekeurde delen van `turnaround/candidates/mahir_turnaround_candidate_v001.webp` (front-gezicht) | uitstraling, haarrichting, karakter |
| **ARTISTIEKE INTERPRETATIE** | `characters/mahir/model/blockout/mahir_blockout_style.yaml` | **alleen** wat de spec niet vastlegt: diepteprofielen, ledemaatdiktes, haarplukken, schoenvorm |
| **3D IMPLEMENTATION** | `characters/mahir/model/blockout/mahir_blockout.blend` (gegenereerd) | niets: het is de uitkomst van spec + style |

Het .blend-bestand wordt **nooit met de hand** bewerkt in deze fase. Elke wijziging loopt via spec of style,
en daarna opnieuw via het script. De spec is niet aangepast om het model passend te maken.

## 2. Coördinatensysteem (vast voor alle characters)

| As | Betekenis |
|---|---|
| **+Z** | omhoog; **vloer = Z 0** |
| **X** | links/rechts; **middellijn X = 0**; **+X = linkerkant van het character** (Blender `.L`-conventie) |
| **Y** | voor/achter; **−Y = voorkant** (het gezicht kijkt naar −Y) |
| **Y = 0** | loodlijn (plumb line) door schoudergewricht, heup en enkel |
| Eenheid | 1 Blender unit = 1 m, metric |

Camera-azimut θ, gemeten vanaf de voorkant richting +X:
- `CAM_FRONT` 0° staat op −Y;
- `CAM_THREE_QUARTER` 45°;
- `CAM_LEFT` 90° staat op +X (ziet de linkerkant; neus naar links in beeld);
- `CAM_BACK` 180°;
- `CAM_RIGHT` 270°.

Dat komt overeen met de view-definities in `modeling_spec.yaml → turnaround`.

## 3. Bestanden

```
characters/mahir/model/blockout/
├── mahir_blockout.blend                  # gegenereerd (compressed), altijd de laatste iteratie
├── mahir_blockout_style.yaml             # artistieke interpretatie (handmatig beheerd)
└── iterations/
    ├── v001/                             # eerste blockout (gearchiveerd, .blend in commit db9eaa9)
    ├── v002/                             # visual correction pass (.blend in commit eb20e0c)
    ├── v003/                             # likeness pass (hoofd); technical blockout base
    └── v003_5_face_recalibrated/         # face-spec v1.5.0, alleen head front/¾/left
        ├── renders/
        │   ├── mahir_blockout_{front,left,right,back,three_quarter}.png   # 2400×3200, 2,5 px/mm
        │   ├── head/mahir_blockout_head_{…}.png                           # 2400×2400, 6 px/mm
        │   └── mahir_blockout_overview.png                                # sheet voor menselijke review
        └── validation/
            ├── mahir_geometry_report.{json,md}   # mesh vs spec, afwijkingen in mm
            ├── mahir_landmarks_measured.json     # gemeten landmarks in template-pixels
            └── turnaround/mahir/…                # rapport van validate_turnaround.py
scripts/blender/
├── blockout_builder.py        # generieke parametrische builder (herbruikbaar voor Malik)
├── build_mahir_blockout.py    # bouwt + bewaart Mahir
├── render_blockout.py         # orthografische renders (Cycles CPU)
├── validate_mahir_geometry.py # geometrie-validatie in Blender
├── make_blockout_overview.py  # overview-sheet (PIL)
└── run_mahir_blockout.sh      # hele pijplijn
```

## 4. Opnieuw bouwen en valideren

**Vereisten**
- **Blender 4.2 LTS** (getest met 4.2.3).
- PyYAML in Blenders eigen Python:
  ```bash
  <blender>/4.2/python/bin/python3.11 -m ensurepip
  <blender>/4.2/python/bin/python3.11 -m pip install pyyaml==6.0.1
  ```
- Voor overview en turnaround-validator: `pip install -r scripts/turnaround/requirements.txt`.

**Alles in één keer**
```bash
BLENDER=/pad/naar/blender ITER=v002 scripts/blender/run_mahir_blockout.sh   # volledige resolutie (~12 min CPU)
BLENDER=/pad/naar/blender scripts/blender/run_mahir_blockout.sh --preview   # snelle 25%-renders (validator faalt dan op canvas)
```

**Of per stap**
```bash
blender -b --factory-startup -P scripts/blender/build_mahir_blockout.py
blender -b characters/mahir/model/blockout/mahir_blockout.blend -P scripts/blender/validate_mahir_geometry.py
blender -b characters/mahir/model/blockout/mahir_blockout.blend -P scripts/blender/render_blockout.py
python3 scripts/blender/make_blockout_overview.py --name mahir
```

**Renderinstellingen**
- Cycles CPU, 16 samples + denoiser, vaste seed.
- Standard view transform, geen DoF, geen motion blur.
- Film transparant; via de compositor over exact `#C8C8C8`.

EEVEE en Workbench hebben een GPU/EGL nodig en zijn in een headless omgeving niet beschikbaar; Cycles CPU werkt overal.

## 5. Wat komt waarvandaan

### 5.1 Rechtstreeks uit `modeling_spec.yaml` (niets hard-coded)

| Onderdeel | Spec-velden |
|---|---|
| Totale lengte, vloer, kruis, knie, enkel, schouderlijn, kin, mond, neus, ooglijn, schedeltop, haartop | `body.landmarks_from_floor_m` |
| Hoofdhoogte H, oogbreedte E | `units.H_m`, `units.E_m` |
| Hoofdbreedte (met/zonder oren), kinbreedte, hoofddiepte neus → achterhoofd | `head.*` (achterprofiel wordt geschaald tot de exacte diepte) |
| Ogen: positie, breedte, opening, afstand, iris, pupil | `eyes.*` |
| Wenkbrauwen: dikte, lengte, afstand, 8° kanteling | `eyes.brows.*` |
| Neus: breedte, hoogte neuspunt, projectie | `nose.*` |
| Mond: breedte, hoogte (gesloten, neutraal) | `mouth.*` |
| Oren: hoogte 78 mm, plaatsing, uitsteekhoek 30°, buitenkant op `width_with_ears` | `ears.*`, `head.width_with_ears` |
| Haar: haartop, silhouetbreedte, volume slapen/achter/boven oren/nek, voorlok-tip | `hair.*`, `eyes.brows` |
| Nekbreedte | `head.neck.width_H` |
| Schouderbreedte (acromion), heupen, taille | `shoulders.*` |
| Armen: bovenarm, onderarm, hand, 45°, 10° elleboogbuiging | `limbs.*`, `turnaround.arm_pose` |
| Hand: lengte 94 mm, palmbreedte, palm/vinger-verhouding | `hands.*` |
| Schoen: lengte, breedte, hoogte, zooldikte | `shoes.*` |
| Kleuren: huid, haar, wenkbrauwen, lippen, sclera, iris, pupil, schoen, zool | `colors.*` |
| Canvas, schaal, camera-framing, achtergrond | `turnaround.*` |
| Landmark-empties `LM_*` | spec (+ templateconstructie voor schouder, elleboog, pols, vingertop) |

### 5.2 Artistieke interpretatie (`mahir_blockout_style.yaml`)

- **Hoofd:** vorm van het diepteprofiel voor en achter, het breedteverloop tussen kin en jukbeen, en het
  begin van de schedelkoepel. De absolute maten (H, breedte, kinbreedte, diepte) blijven exact spec.
- **Wangen:** volume en positie. De ogen steken iets uit; de neus-ellipsoïde heeft een diepte; de mond heeft een dikte.
- **Oren:** vorm (breedte en dikte van de schelp) en een verbindingsstuk naar de schedel. De hoogte, plaatsing,
  hoek en uitsteekmaat komen uit de spec.
- **Romp:** de dieptes, en de vorm tussen de spec-punten (heup, taille, schouder). De nekbasis
  (trapezius) ligt ±12 mm boven de schouderlijn; anders oogt de nek onnatuurlijk lang.
- **Ledematen:** alle straal- en diktewaarden van armen, benen, gewrichten, palm en vingers.
- **Beenpositie:** voetmiddens op ±60 mm van de middellijn (heupgewrichtsafstand).
  **Interpretatie:** de spec-tekst zegt "afstand tussen de voetmiddens = heupbreedte". Letterlijk
  (221 mm) zouden de benen buiten het bekken staan. **Bevestigen of corrigeren.**
- **Schoenvorm:** bovenwerk en kraag. Lengte, breedte, hoogte en zool zijn spec.
- **Haar:** een haarkap met dikteverloop tussen de spec-volumes, 12 plukken en 3 voorlokken.
  - De vorm volgt de goedgekeurde hero-richting: warrig, plukken omhoog, geen krullen, korte zijkanten,
    korte getaperde nek.
  - Eén pluk is exact vastgepind op de haartop, twee op de haarbreedte. De rest wordt automatisch
    begrensd binnen haartop, haarbreedte en haarvolume achter.
- **Mannequinkleur** `#9AA3AD` voor romp en ledematen: een neutrale bodysuit, nog geen kleding.

**Nieuw in style/builder v2.0.0 (iteratie v002):**
- **Gezichtsvolumes** (`face_volumes`): wangen, onderwang, oogkassen en een lichte wenkbrauwboog, vloeiend in het
  hoofdoppervlak. Ze zijn begrensd door de spec-hoofdbreedte en werken niet onder t = 0,07, dus de kinbreedte van
  91 mm blijft exact.
- **Oogleden** (`lids`): een zwaar bovenlid dat exact 10% van de iris bedekt (spec) en een zachte onderrand net
  onder de iris.
- **Wenkbrauwen** (`brow_shape`): taps, binnenkant zwaarder, lichte boog. Dikte, lengte en 8° komen uit de spec.
- **Neus** (`nose`): één brede knop (breedte = spec), 15° opgewipt, op een lage ingebedde basis. De neuspunt ligt exact
  op de spec-hoogte en -projectie.
- **Haar** (`flow`, `locks`, `forelocks`):
  - rijen overlappende brede lokken langs een stroming (voor omhoog/achteruit, zij achteruit, achter omlaag),
    met een vaste seed, dus reproduceerbaar en asymmetrisch;
  - accentlokken op kruin en voorkant; pins op de spec-haartop en -haarbreedte;
  - automatisch begrensd op het haarvolume achter; oren vrij.
**Nieuw in style/builder v3.0.0 (iteratie v003, likeness pass, alleen het hoofd):**
- **Gezicht:** breedste punt op wanghoogte, schedel erboven optisch smaller (maximaal 0,95 van de spec-breedte);
  vollere, lagere wangen. Het slaapvolume blijft absoluut t.o.v. de spec-breedte.
- **Ogen:** gebogen lidranden die de ronding van het oog volgen. De buitenooghoek ligt iets hoger. Dunnere leden.
  Minimale symmetrische mondhoek-lift (1,5 mm) voor een vriendelijk-neutrale uitdrukking.
- **Wenkbrauwen:** meer boog (positie, lengte en dikte ongewijzigd).
- **Neus:** compacte knop, veel minder brug; projectie vooral in de punt.
- **Haar:**
  - minder, maar bredere en golvende lokken (`wave_H`);
  - 3 grote ponylokken schuin over het voorhoofd, nooit lager dan het spec-anker;
  - hogere, dunne voorrand van de haarkap (geen "pet-rand").

- **Lichaam:** armen, dijen en onderbenen ±15–20% voller; de dijen sluiten exact aan op de spec-heupbreedte (221 mm).
  Vollere trapezius en nekbasis; zacht buikje.

## 6. Landmarks en objecten

**Landmark-empties** (collectie `LANDMARKS`, niet zichtbaar in renders, `mm_source = modeling_spec.yaml`):
- `LM_FLOOR`, `LM_CROTCH`, `LM_CHIN`, `LM_MOUTH`, `LM_NOSE_TIP`, `LM_EYE_LINE`, `LM_SKULL_TOP`, `LM_HAIR_TOP`;
- per kant (`_L` / `_R`): `LM_ANKLE`, `LM_KNEE`, `LM_SHOULDER` (acromion), `LM_ELBOW`, `LM_WRIST`,
  `LM_FINGERTIP`, `LM_EYE`, `LM_EAR_TOP`, `LM_EAR_BOTTOM`.

**Objecten** heten `MAHIR_<ONDERDEEL>[_L|_R]`, met custom property `mm_part` voor de validator.
- Gewrichtsbollen (`SHOULDER_JOINT`, `ELBOW`, `WRIST`, `KNEE`, `ANKLE`) hebben hun origin exact in het
  gewrichtscentrum.
- Collecties: `MAHIR_BLOCKOUT` → `HEAD`, `FACE`, `HAIR`, `BODY`, `ARMS`, `LEGS`, `SHOES`; plus `LANDMARKS`,
  `CAMERAS` en `LIGHTS`.

**Camera's:**
- Body: `CAM_FRONT`, `CAM_THREE_QUARTER`, `CAM_LEFT`, `CAM_BACK`, `CAM_RIGHT`.
  Orthografisch, ortho scale 1,28 m verticaal, hoogte 0,58 m.
- Head: `CAM_HEAD_*`. Ortho 0,40 m, midden 1,0163 m.
- Alle camera's staan horizontaal (geen tilt), op dezelfde hoogte en met hetzelfde doel. De framing is
  pixel-identiek aan de turnaround-templates.

## 7. Validatie

1. **`validate_mahir_geometry.py`** meet de **geëvalueerde mesh** (inclusief modifiers) en vergelijkt met de spec.
   - Standaardtolerantie **2 mm**; haarvolume achter/slapen en taille 3 mm; symmetrie 0,5 mm.
   - De `LM_*`-empties worden bewust niet gebruikt, zodat de meting niet circulair is.
   - De gemeten landmarks worden omgerekend naar template-pixels.
2. **`validate_turnaround.py`** (bestaand) controleert de renders met die gemeten landmarks:
   canvas, achtergrond, vloer, lengte, middellijn, links/rechts, verhouding en landmarks.

Resultaten: zie §8.

## 8. Resultaten

### 8.1 Iteratie v001 (gearchiveerd)

**Geometrie** (`validation/mahir_geometry_report.md`): **64 PASS · 0 WARNING · 4 FAIL** (+1 INFO).
- De enige FAILs zijn het spec-conflict uit §9:
  - `elbow_L`/`elbow_R` −31,98 mm (0,6394 m gemeten, 0,67138 m volgens de template);
  - `wrist_L`/`wrist_R` −30,36 mm (0,53425 m gemeten, 0,5646 m volgens de template).
- Alle andere maten liggen binnen **≤ 0,5 mm** van de spec: lengte, schedel, haartop, schouder, kruis, knie,
  enkel, hand 94 mm, schouderbreedte, oren 78 mm, schoenen, ogen, neus, mond, symmetrie.
- De grootste resterende afwijking is `ear_protrusion` +0,5 mm. Die komt uit de afronding in de spec zelf
  (1,15 H − 0,87 H vs. 36 mm).

**Turnaround-validator** (`validation/turnaround/mahir/`): **174 PASS · 0 WARN · 4 FAIL**.
- De 4 FAILs zijn dezelfde elleboog- en polslandmarks in front en back (+79,9 px ≙ 32 mm, +75,9 px ≙ 30,4 mm).
- Canvas, achtergrond, vloer, totale lengte, haartop, middellijn, links/rechts-spiegeling, hoofdhoogte en
  alle overige landmarks zijn PASS.
- De verhouding Malik/Mahir is niet getest (alleen Mahir).

**Visuele review t.o.v. `mm_character_sheet_v001.png`** (2026-09-26):

| Onderdeel | Oordeel |
|---|---|
| Gezicht lijkt op Mahir | FAIL |
| Hoofdvorm | WARNING |
| Ogen | WARNING |
| Wenkbrauwen | WARNING |
| Oren | PASS |
| Neus | WARNING |
| Mond | PASS |
| Kin/kaak | WARNING |
| Haarvorm en silhouet | FAIL |
| Lichaamsverhoudingen | WARNING |
| Handen | PASS |
| Voeten | PASS |
| Kinderuitstraling | FAIL |
| Overall herkenbaarheid | FAIL |

**Conclusie: BLOCKOUT NEEDS VISUAL CORRECTIONS.** De geometrie klopt; de artistieke interpretatie
(`mahir_blockout_style.yaml` en de vormfuncties in de builder) moet worden verbeterd. `modeling_spec.yaml`
hoeft daarvoor niet te veranderen. Daarnaast is een beslissing nodig over het armconflict (§9).

### 8.2 Iteratie v002: visual correction pass (2026-09-26)

Spec v1.3.0 · style v2.0.0 · builder v2.0.0 · outputs in `iterations/v002/`.

**Geometrie:** **81 PASS · 2 WARNING · 0 FAIL** (+1 INFO).
- Het armconflict is weg (optie A): elleboog, pols en schoudergewricht zijn PASS.
- De 2 WARNINGs zijn `eye_visible_opening_L/R`: 38,28 mm tegen 46,8 mm (−8,52 mm). Dat is de spec-contradictie uit §9b.
- Nieuwe checks, allemaal PASS: bovenlid 10% iris, onderlid net onder de iris, kinbreedte 91 mm, nekbreedte 104 mm,
  wenkbrauwlengte, neusprojectie 26 mm.

**Turnaround-validator:** **178 PASS · 0 WARN · 0 FAIL.**

**Visuele review t.o.v. de hero-reference:**

| Onderdeel | v001 | v002 | Toelichting v002 |
|---|---|---|---|
| Gezicht | FAIL | WARNING | Zware leden en dikke wenkbrauwen geven karakter, maar de blik leest streng/ouder in plaats van zelfverzekerd-vriendelijk |
| Hoofdvorm | WARNING | WARNING | Ronder en voller, maar nog smaller en langer dan het brede, ronde hero-gezicht; breedste punt ligt te hoog |
| Ogen | WARNING | WARNING | Ze zitten nu in oogkassen met leden (goed), maar ogen klein t.o.v. hero; vlakke lidrand maakt ze slaperig/nors; zichtbare opening is een spec-contradictie |
| Wenkbrauwen | WARNING | PASS | Dik, donker, taps, binnenkant zwaarder, lichte boog |
| Oren | PASS | PASS | Groot, uitstekend, vrij |
| Neus | WARNING | WARNING | Één knop op een zachte basis, maar leest in front nog als lange neus met bolletje |
| Mond | PASS | PASS | Neutraal, gesloten, 90 mm |
| Kaak/kin | WARNING | PASS | Zachte U-vorm, ronde kin, geen harde hoeken |
| Haar | FAIL | WARNING | Geen helm of doornen meer; warrige lokken naar achteren, asymmetrisch, oren vrij. Maar de lokken zijn kort en "veerachtig" en de pony is een rij kleine puntjes in plaats van brede lokken die schuin over het voorhoofd vallen |
| Nek | WARNING | WARNING | Vollere nekbasis helpt, maar de nek leest nog lang en smal (65 × 104 mm gelockt) |
| Lichaam | WARNING | WARNING | Voller en minder slungelig, maar nog mannequin-achtig slank |
| Kinderuitstraling | FAIL | WARNING | Duidelijk beter, maar het gezicht leest ouder dan 6 jaar |
| Overall Mahir-herkenbaarheid | FAIL | FAIL | Oren, wenkbrauwen en haarrichting wijzen naar Mahir, maar zonder naam of kleur herken je hem nog niet |

**Conclusie v002: BLOCKOUT NEEDS ANOTHER VISUAL PASS.**

### 8.3 Iteratie v003: likeness pass, alleen het hoofd (2026-09-26)

Spec v1.4.0 · style v3.0.0 · builder v3.0.0 · outputs in `iterations/v003/`. Het lichaam is niet gewijzigd.

**Werkwijze:** 3 interne correctierondes op het hoofd, telkens met front, ¾ en left naast de hero-reference.
1. **Ronde 1:** gezicht breed op de wangen, gebogen oogleden, compacte neus, grote golvende lokken.
2. **Ronde 2:** rondere ogen (ooghoeken hoger), minimale mondhoek-lift, diagonale voorlokken.
3. **Ronde 3:** de "pet-rand" van de haarkap verwijderd, hogere haarlijn, voorste lok meer naar achteren.

**Geometrie:** **81 PASS · 0 WARNING · 0 FAIL** (+3 INFO). De oogopening is nu een gewone check (spec v1.4.0): PASS.

**Turnaround-validator:** **178 PASS · 0 WARN · 0 FAIL.**

**Visuele review t.o.v. de hero-reference (alleen hoofd):**

| Onderdeel | v002 | v003 | Toelichting v003 |
|---|---|---|---|
| Gezicht | WARNING | WARNING | Duidelijk ronder, zachter en jonger; de charme van het hero-gezicht (grote heldere ogen, bolle wangen) is er nog niet |
| Hoofdvorm | WARNING | PASS | Breed op de wangen, zacht toelopend naar een ronde kin; schedel erboven smaller |
| Ogen | WARNING | WARNING | Gebogen leden, niet meer slaperig; maar ogen lezen klein en smal t.o.v. de grote ronde hero-ogen |
| Blik | n.v.t. | WARNING | Neutraal en rustig, niet meer streng; "vriendelijk-zelfverzekerd" komt nog maar beperkt over |
| Wenkbrauwen | PASS | PASS | Dik, donker, taps, lichte boog |
| Oren | PASS | PASS | Groot, uitstekend, vrij |
| Neus | WARNING | PASS | Compact rond knopneusje, projectie in de punt, geen lange neus meer |
| Mond | PASS | PASS | Neutraal-vriendelijk |
| Kaak/kin | PASS | PASS | Zachte U-vorm |
| Haar | WARNING | WARNING | Geen helm of stekels; grote golvende asymmetrische lokken omhoog en naar achteren. Maar de pony leest als een golvende rand in plaats van 2-3 duidelijke diagonale lokken, en het volume blijft kleiner dan in de hero |
| Kinderuitstraling | WARNING | PASS | Hoofd leest als een jong kind |
| Overall Mahir-herkenbaarheid | FAIL | FAIL | Mahir-kenmerken aanwezig (oren, wenkbrauwen, donker warrig haar, rond gezicht), maar niet onmiskenbaar dezelfde Mahir |

**Conclusie v003: BLOCKOUT NOT READY TO LOCK.**

### 8.4 Iteratie v003.5: face-spec v1.5.0 (2026-09-26)

Een technische tussenversie: v003 met uitsluitend de gerecalibreerde face-spec (style v3.5.0, alleen opnieuw getimed).
- **Geometrie:** 86 PASS · 0 WARNING · 0 FAIL.
- **Renders:** alleen head front, three_quarter en left.
- **Resultaat en visuele vergelijking:** `docs/MAHIR_FACE_SPEC_RECALIBRATION.md` §8. Conclusie: **FACE SPEC READY FOR SCULPT**.
- De turnaround-validator is niet gedraaid: er zijn bewust geen body-renders gemaakt voor deze tussenversie.

## 9. Schoudergewricht en A-pose: opgelost in spec v1.3.0 (optie A)

**Het probleem (v001):** de A-pose-constructie (v1.1.0) liet de armas door het **acromion** lopen. Een arm met volume
zou dan boven de gelockte schouderlijn uitsteken.

**Besluit van de eigenaar (2026-09-26): optie A.**
- Het **schoudergewricht** is het gewrichtscentrum. Het ligt **één armstraal** (`arm_radius_at_shoulder` = 0,14 H =
  36,4 mm) **onder** de gelockte schouderlijn, zó dat de bovencontour van de bovenarm precies door het acromion loopt:
  - `z = schouderlijn − r`
  - `|x| = acromion_x − r (1 − cos a) / sin a` (bij 45°: `− 0,414 r`)
- Elleboog, pols en vingertop worden daarvan afgeleid via de gelockte segmentlengtes.

**Waar vastgelegd:** `modeling_spec.yaml → turnaround.arm_pose.shoulder_joint`; `mm_spec.py` (templates én
validators); blockout-builder.

De templates tonen nu het gewricht (cirkel), het acromion (vierkantje) en de bovencontour (stippellijn).
Geen enkele v1.0-lichaamsmaat is gewijzigd. Mahir: gewricht (114,9 mm; 756,6 mm), elleboog 635,0 mm, pols 528,2 mm.

## 9b. Zichtbare oogopening: opgelost in spec v1.4.0

**Het probleem (v002):** de spec combineerde vier eisen die niet tegelijk konden:
- opening 0,78 E;
- iris 0,68 E, gecentreerd op de ooglijn;
- bovenlid bedekt ±10% van de iris;
- onderlid net onder de iris.

**Besluit van de eigenaar (2026-09-26):** de zichtbare opening wordt **0,64 E** (38,4 mm). Iris, ooglijn, 10%-bovenlid
en onderlid blijven.
- **Afgeleid:** de bovenlidrand ligt +0,272 E boven de ooglijn, de onderlidrand −0,368 E (≈ 1,7 mm onder de iris).
- **Wenkbrauwen:** `gap_above_eye` is herschreven van 0,25 E naar 0,32 E (t.o.v. de nieuwe opening). De absolute
  positie van de wenkbrauwen is daardoor **ongewijzigd**; hetzelfde geldt voor het voorlok-anker.
- **Oogbol:** de hoogte (`eyeball_height_E`, stijl) is losgekoppeld van de zichtbare opening. De validator meet de opening
  tussen de lidranden, in het eigen oogframe, in het midden van het oog.

## 10. Beperkingen

- Primitive/loft-geometrie zonder rig-topologie: geschikt als maat- en silhouetreferentie, **niet** als basis voor
  riggen. Het definitieve model wordt later hierop gesculpt of geretopologiseerd.
- Het haar is een volume-benadering (kap + plukken), geen definitief kapsel.
- De oogopening wordt voorgesteld door een afgeplatte oogbol, zonder oogleden.
- `.blend` en PNG's staan zonder Git LFS in de repo (klein, compressed); LFS komt bij het master model.
