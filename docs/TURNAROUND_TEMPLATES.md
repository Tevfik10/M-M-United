# Turnaround-templates en validatie

> Fase: **turnaround template generation**. De templates zijn **lege technische tekenvellen**:
> er is geen character op getekend. De definitieve views van Mahir en Malik worden er later op gemaakt en
> daarna automatisch gevalideerd.
>
> Geometrische source of truth: `characters/<naam>/modeling_spec.yaml` (Mahir v1.5.0, Malik v1.3.0).
> Visuele identity source of truth: `characters/_reference/mm_character_sheet_v001.png`.
> Bij een maatconflict wint de YAML; bij een identity-conflict wint de goedgekeurde character reference.

---

## 1. Structuur

```
characters/<naam>/turnaround/
├── template/                                 # GEGENEREERD, niet met de hand bewerken
│   ├── <naam>_body_<view>_template.png       # opaak RGB: achtergrond #C8C8C8 + hulplijnen
│   ├── <naam>_body_<view>_guides.png         # RGBA: alleen hulplijnen (transparant), overlay op een render
│   ├── <naam>_head_<view>_template.png
│   ├── <naam>_head_<view>_guides.png
│   ├── <naam>_body_overview.png              # verkleind overzicht van 5 views (alleen ter inzage)
│   ├── <naam>_head_overview.png
│   ├── <naam>_turnaround_template.json       # alle landmarks (mm + px), breedtes, Blender-plaatsing
│   ├── <naam>_landmarks_expected.json        # verwachte landmark-y per view = sjabloon voor final/
│   └── MANIFEST.json                         # pixel-sha256 per bestand + spec-sha256
├── final/                                    # definitieve, goedgekeurde views (nu leeg)
└── validation/                               # rapporten van de validator
characters/_shared/turnaround_validation/     # rapport lengteverhouding Mahir/Malik

scripts/turnaround/
├── mm_spec.py              # leest modeling_spec.yaml en leidt alle maten af (gedeeld)
├── generate_templates.py   # maakt de templates
├── validate_turnaround.py  # valideert final/
├── requirements.txt
└── fonts/                  # DejaVu Sans (vrije licentie, zie DejaVu_LICENSE.txt) voor reproduceerbare labels
tests/test_turnaround.py    # unittest: spec, reproduceerbaarheid, validator
```

`<view>` ∈ `front`, `left`, `right`, `back`, `three_quarter`:

| View | Definitie |
|---|---|
| `front` | kijkt recht in de lens |
| `left` | **linkerkant** van het character zichtbaar; neus wijst naar links in beeld (Blender *Right* view, Numpad 3) |
| `right` | **rechterkant** zichtbaar; neus wijst naar rechts in beeld (Blender *Left* view, Ctrl+Numpad 3) |
| `back` | achterkant (Blender *Back*, Ctrl+Numpad 1) |
| `three_quarter` | 45° gedraaid, linkerwang naar de camera |

Per character: 10 views × 2 varianten (template + guides) + 2 overzichten = **22 lossless PNG's**.

---

## 2. Resoluties en schaal

| Set | Canvas | Schaal | Anker | Middellijn |
|---|---|---|---|---|
| **Body** | **2400 × 3200 px** | 2,5 px/mm (0,4 mm/px) | vloer op **y = 3050** | x = 1200 |
| **Head** | **2400 × 2400 px** | 6 px/mm (0,167 mm/px) | kin op **y = 2150** | x = 1200 |
| Overview | 3120 × 880 (body) / 3120 × 680 (head) | ¼ | – | – |

Beide characters delen **exact dezelfde schaal, vloerlijn en middellijn**. Dat maakt de verhouding
Malik/Mahir = 0,87 direct zichtbaar en meetbaar.

| | Mahir | Malik |
|---|---|---|
| Body: vloer → haartop | 2937,5 px | 2595 px |
| Body: vloer → schedeltop | 2795 px | 2435 px |
| Head: kin → haartop | 1902 px | 1914 px |
| Head: hoofdhoogte H | 1560 px | 1530 px |

Beide body-views zijn ruim boven de gevraagde **2048 px**. Op de head-templates is het gezicht
±1500 px hoog, en dat is genoeg voor nauwkeurig modelleren van ogen, neus en mond.

---

## 3. Hulplijnen

Alle y-waarden in px op het canvas, gegenereerd uit de spec. De JSON in `template/` is leidend;
deze tabel is een kopie ter inzage.

**Body** (vloer y = 3050; Mahir spec v1.5.0, Malik v1.3.0):

| Landmark | Mahir y | Malik y | Kleur |
|---|---|---|---|
| Hair top | 112,5 | 455,0 | bruin-grijs |
| Skull top | 255,0 | 615,0 | blauw-grijs |
| Eye line | 595,0 | 997,5 | blauw-grijs |
| Chin | 905,0 | 1252,5 | blauw-grijs |
| Shoulder | 1067,5 | 1360,0 | groen-grijs |
| Elbow (A-pose) | 1462,6 | 1710,9 | rood-grijs |
| Wrist (A-pose) | 1729,5 | 1946,0 | rood-grijs |
| Crotch | 2107,5 | 2252,5 | groen-grijs |
| Knee | 2582,5 | 2667,5 | groen-grijs |
| Ankle | 2887,5 | 2902,5 | groen-grijs |
| Floor | 3050 | 3050 | donkergrijs, doorgetrokken |

**Head** (kin y = 2150): hair top, skull top, brow (onderkant), eye top/line/bottom, nose tip, mouth, chin.

**Verder per view:**
- **alle views:** body centerline (verticaal, x = 1200); mm-liniaal links (tick per 10 mm, label per 100/50 mm);
  H-liniaal rechts (hoofdhoogtes vanaf de schedeltop, tick per 0,5 H); titelblok met character, set, view,
  schaal, spec- en templateversie.
- **front / back (body):** breedtemarkers voor hoofd, haarsilhouet, schouders (acromion) en heupen;
  A-pose-armconstructie (45°, gestrekt) vanaf het **schoudergewricht** (spec v1.3.0), met cirkels op gewricht,
  elleboog, pols en vingertop; het acromion als vierkantje, met de bovencontour van de bovenarm als stippellijn.
- **three_quarter:** dezelfde markers, lateraal × cos 45° (**indicatief**: diepte telt niet mee in een orthografische ¾).
- **left / right:** de middellijn is de loodlijn (plumb line). De head-set toont de hoofddiepte
  (**maat exact, positie indicatief**: gecentreerd op de middellijn).
- **head front / ¾:** oogkaders (E × zichtbare opening), iriscirkels, neus- en mondbreedte, kinbreedte, nek;
  oren met hun **definitieve** hoogte en plaatsing (Mahir 78 mm, Malik 61 mm); in left/right als hoogtemarkering.

Kleuren zijn gedempt, met lijnen van 2 px. Op de achtergrond `#C8C8C8` zijn ze duidelijk zichtbaar, maar ze domineren niet.

---

## 4. Opnieuw genereren

```bash
pip install -r scripts/turnaround/requirements.txt
python3 scripts/turnaround/generate_templates.py                 # beide characters
python3 scripts/turnaround/generate_templates.py --characters malik
python3 scripts/turnaround/generate_templates.py --check         # verifieer zonder te schrijven
```

- Het script leest **alleen** `modeling_spec.yaml`; geen enkele maat staat hard-coded in de code.
- **Reproduceerbaarheid:** `MANIFEST.json` bevat per bestand een sha256 over de *ruwe pixeldata*
  (onafhankelijk van PNG-compressie) plus de sha256 van de spec. `--check` rekent alles opnieuw uit en
  faalt (exit 1) bij elk verschil, ook als de spec is gewijzigd zonder de templates te regenereren.
- Het lettertype zit in de repo (`scripts/turnaround/fonts/DejaVuSans.ttf`), zodat labels op elke machine
  hetzelfde renderen. Wel kan een andere Pillow/FreeType-versie tekst-antialiasing minimaal anders renderen;
  `--check` meldt dat dan, en regenereren is veilig.
- Wijzigt de spec, dan bump je `spec_version`, regenereer je, en commit je templates + MANIFEST samen.

## 5. Gebruik als Blender reference image

`<naam>_turnaround_template.json → sets.<set>.blender_image_plane` geeft per set:

| | Body | Head (Mahir / Malik) |
|---|---|---|
| Plane-grootte | 0,96 × 1,28 m | 0,40 × 0,40 m |
| Plane-midden (z) | 0,580 m | 1,0163 m / 0,8773 m |

Met deze waarden valt de vloer op z = 0 en de middellijn op x = 0 (front/back) of y = 0 (left/right), en
kloppen 1 BU = 1 m. Gebruik voor een definitieve render het `_template.png` als achtergrond of het
`_guides.png` als overlay. (Het Blender-script dat dit automatisch plaatst, hoort bij de volgende fase.)

---

## 6. Valideren van een definitieve turnaround

### 6.1 Wat inleveren

In `characters/<naam>/turnaround/final/`:

1. 10 PNG's `<naam>_<set>_<view>.png`: exacte canvasmaat, **schone render zonder hulplijnen of tekst**,
   achtergrond `#C8C8C8`, geen slagschaduw, character exact op vloerlijn en middellijn.
2. `<naam>_landmarks.json`: kopie van `template/<naam>_landmarks_expected.json`, waarin de **werkelijk
   gemeten** y-pixel van elke landmark staat (bijv. afgelezen op de guides-overlay in Krita/Blender).
   Ogen, kin en schedeltop zijn onder haar en kleding niet betrouwbaar automatisch te detecteren, en
   daarom worden ze geannoteerd. De validator controleert wel of die annotatie klopt met het silhouet.

### 6.2 Draaien

```bash
python3 scripts/turnaround/validate_turnaround.py                    # beide + verhouding
python3 scripts/turnaround/validate_turnaround.py --characters mahir # één character (geen verhoudingscheck)
```

Rapporten: `characters/<naam>/turnaround/validation/<naam>_validation_report.{json,md}` en
`characters/_shared/turnaround_validation/mahir_malik_validation_report.{json,md}`.
Exit code 0 = geen FAIL.

### 6.3 Controles

Alle toleranties komen uit `tolerances` in `modeling_spec.yaml`:

| # | Controle | Hoe | Tolerantie |
|---|---|---|---|
| 1 | Bestand aanwezig | alle 10 views + landmarks.json | – |
| 2 | **Canvas dimensions** | exact 2400×3200 / 2400×2400; RGB of volledig opake RGBA | exact |
| 3 | Achtergrond | mediaan van de 4 hoeken = `#C8C8C8` | ±3 per kanaal |
| 4 | **Floor alignment** | laagste silhouetpixel op y = 3050 (body) | 6 mm = 15 px |
| 5 | **Total character height** | vloer → hoogste pixel (haartop) | 0,5% |
| 6 | Haartop | hoogste pixel = spec-haartop (body én head) | 6 mm / 2 mm |
| 7 | Middellijn | front/back: silhouet (onder de schouder, resp. ooglijn → kin) gecentreerd op x = 1200 | 6 mm |
| 8 | **Links/rechts alignment** | left en right even hoog, zelfde haartop, en right gespiegeld om de middellijn valt samen met left | 0,5% / 6 mm / IoU ≥ 0,85 |
| 9 | Consistentie tussen views | haartop en vloer gelijk in alle 5 views | 6 mm |
| 10 | **Eye line, shoulder, crotch, knee**, ankle, elbow, wrist, chin, skull top, nose, mouth | geannoteerde y tegen de spec, per view | body 6 mm (15 px) · head 2 mm (12 px) |
| 11 | **Head height** | kin − schedeltop = H | 1,5% |
| 11b | Oren | `ear_top` / `ear_bottom` in head front/back/left/right tegen de spec. **Optioneel**: als de annotatie ontbreekt (bijv. Maliks oor onder de krullen) volgt SKIP | 2 mm (12 px) |
| 12 | Landmarks tussen views | elke landmark gelijk in alle views waarin hij voorkomt | 6 mm |
| 13 | Annotatie ↔ silhouet | geannoteerde haartop/vloer = gemeten hoogste/laagste pixel | 6 mm / 2 mm |
| 14 | Kruis automatisch | front/back: gat tussen de benen langs de middellijn (alleen **WARN**; ruime broeken wijken af) | 12 mm |
| 15 | **Verhouding Mahir/Malik** | vloer → schedeltop (annotaties) = 0,87 | ±0,01 |
| 16 | Verhouding silhouet | vloer → haartop (pixels) = spec-verhouding 0,883 | ±0,01 |

Statussen: **PASS**, **FAIL**, **WARN** (telt niet als fout) en **SKIP** (niet meetbaar, met reden).

### 6.4 Tests

```bash
python3 -m unittest tests.test_turnaround -v
```

- Controleert de spec (verhouding 0,87, segmentsommen, gedeelde canvas, ≥ 2048 px).
- Controleert of de gecommitte templates exact reproduceerbaar zijn.
- Valideert een **synthetische grijze testpop**, die alleen in een tijdelijke map bestaat: een correcte
  turnaround moet slagen, en verkeerde canvas, zweven, off-center, links/rechts verschoven, verkeerde
  verhouding, verkeerde hoofdhoogte en een ingeleverd template moeten allemaal falen.

---

## 7. Vastgelegde beslissingen (spec v1.2.0, 2026-09-25)

1. **Oren: definitief.** De numerieke oorhoogte wint: **Mahir 78 mm**, **Malik 61 mm**.
   - Plaatsing: onderkant op neuspunt-hoogte, bovenkant = onderkant + oorhoogte (`ears.placement_above_chin_m`).
   - Het tekstuele anker "ooglijn → neuspunt" is vervallen.
   - Mahirs grote, uitstekende oren zijn een identity feature; die van Malik zijn duidelijk minder prominent.
   - In de templates is het oor geen indicatieve lijn meer. De validator controleert het als optionele landmark.
2. **Enkelhoogte: bevestigd.** Mahir 65 mm (0,25 H), Malik 59 mm (0,23 H).
3. **Elleboog en pols: bewuste vereenvoudiging.** Ze worden berekend met een **gestrekte** arm in A-pose 45°,
   vanaf het **schoudergewricht** (spec v1.3.0, optie A: gewrichtscentrum één armstraal onder de schouderlijn,
   bovencontour van de arm door het acromion). De 10° elleboogbuiging uit de spec zit niet in de constructie;
   het effect is < 2 mm en voor deze reference templates niet relevant. Vastgelegd in
   `turnaround.arm_pose.shoulder_joint` en `turnaround.arm_pose.elbow_bend_deg_ignored`.
4. **Voorlopig indicatief** (`turnaround.provisional`): de laterale posities in de **three_quarter**-view en de
   **positie** van de hoofddiepte in left/right. Deze worden visueel gelockt bij goedkeuring van de
   daadwerkelijke character turnaround. De validator controleert daar alleen hoogtes en silhouet.
5. De templates in `template/` blijven onbewerkt. Tekenen gebeurt op een **kopie**, en de schone render
   gaat naar `final/`.

---

## 8. Volgende fase: final character turnaround creation (nog niet gestart)

Source of truth tijdens deze fase:
- **visual identity:** `characters/_reference/mm_character_sheet_v001.png`;
- **geometry:** `characters/<naam>/modeling_spec.yaml`;
- **geometrische controlelaag:** deze templates + `validate_turnaround.py`.

```
character sheet + modeling_spec + templates
  -> high-resolution MAHIR turnaround (10 views + landmarks.json in final/)
  -> validate_turnaround.py --characters mahir
  -> visual identity review (naast hero, portret en expressies van de sheet)
  -> correcties -> opnieuw valideren
  -> MAHIR TURNAROUND LOCK
  -> dezelfde route voor MALIK -> validator incl. verhouding Malik/Mahir
  -> MALIK TURNAROUND LOCK
  -> pas daarna Blender modeling
```

Omdat Mahir eerst alleen wordt gevalideerd, draait de verhoudingscontrole (#15/#16) pas zodra ook Malik
in `final/` staat.
