# Mahir: character sculpt v001 (Fase 2B, alleen hoofd)

> **Status:** sculpt v001 afgerond (2026-09-26). **Conclusie: SCULPT HEAD NEEDS CORRECTIONS** (§7).
> Geometrische basis: `characters/mahir/modeling_spec.yaml` **v1.5.0 (gelockt, niet gewijzigd)**.
> Base mesh: blockout v003.5 (`characters/mahir/model/blockout/iterations/v003_5_face_recalibrated/mahir_blockout_v003_5.blend`, ongewijzigd bewaard).

## 1. Werkwijze

Deze sculpt is een **gescripte, reproduceerbare sculpt-pass**. Het is geen interactieve handsculpt: in deze omgeving is
alleen headless Blender beschikbaar, zonder tablet en zonder viewport. Het script bouwt de base mesh v003.5 exact opnieuw op met
de blockout-builder. Daarna voert het drie passes uit op die mesh. Het verandert alleen **stijlwaarden** en nooit spec-waarden.

| Stap | Wat |
|---|---|
| Huid | Hoofd, nek, oogleden, neus en lippen worden via een voxel-remesh (0,8 mm) samengevoegd tot één huid. Daarna volgen smoothing, een tweede remesh (0,7 mm) en nog een smoothing. |
| Oogopening | Per oog wordt in het eigen oogframe een amandelvormige opening uit de huid gesneden (boolean). De smalste doorsnede is exact de spec-opening van 0,74E. |
| Oren | Het organische oor bestaat uit een schelp, een opgerolde helix, de antihelix, de tragus en de lel. Concha en cymba zijn als kommen uitgesneden. Een oorwortel loopt de schedel in. Na een remesh wordt het oor gepind op 78 mm hoogte, de gekozen hoogte en de buitenkant `width_with_ears/2`. |
| Haar | Minder en dikkere clumps worden samengesmolten tot één massa (remesh 1,0 mm, lichte smoothing). Er zijn drie aparte diagonale voorlokken. Daarna volgt een her-pin op de haartop (1,175 m) en de gekozen breedte. |
| Opslag | Collapse-decimate van de dichte remesh-meshes. De validatie en de renders gebeuren op de opgeslagen mesh. |

Bestanden:

| Pad | Inhoud |
|---|---|
| `characters/mahir/model/sculpt/v001/mahir_sculpt_v001.yaml` | alle sculpt-parameters per pass (artistiek, geen spec) |
| `characters/mahir/model/sculpt/v001/mahir_sculpt_head_v001.blend` | eindversie (hoofd + nek, geen lichaam) |
| `characters/mahir/model/sculpt/v001/passes/pass{1,2,3}/` | per pass: snelle renders, hero-vergelijking en validatie (.blend niet in git, reproduceerbaar) |
| `characters/mahir/model/sculpt/v001/renders/` | eindrenders front/three_quarter/left/right/back + `clay/` (grijs, zonder kleur) |
| `characters/mahir/model/sculpt/v001/validation/` | geometrie-rapport tegen spec v1.5.0 (JSON + MD) |
| `characters/mahir/model/sculpt/v001/mahir_sculpt_head_v001_{overview,vs_hero,clay_vs_hero}.png` | overzicht en vergelijkingen |
| `scripts/blender/sculpt/` | `sculpt_mahir_head_v001.py`, `validate_mahir_sculpt_head.py`, `render_sculpt_head.py`, `run_mahir_sculpt*.sh` |
| `scripts/analysis_sculpt_compare.py` | vergelijkingsblad hero vs render |
| `tests/test_sculpt.py` | bewaakt dat de sculpt-config binnen de gelockte spec blijft |

```bash
BLENDER=/pad/naar/blender scripts/blender/sculpt/run_mahir_sculpt.sh          # alles (3 passes + eindversie)
BLENDER=/pad/naar/blender scripts/blender/sculpt/run_mahir_sculpt_pass.sh 2   # één pass
```

`scripts/blender/blockout_builder.py` accepteert nu een optionele stijl-dict (`Blockout(name, style)`). Zonder dat argument
bouwt de builder exact v003.5 zoals voorheen.

## 2. Passes (telkens front / three_quarter / left, naast de hero vergeleken)

**PASS 1: grote volumes**
- Rondere kinderkaak: breder tussen kin en mond. De kinbreedte zelf blijft de spec.
- Voller wangvolume en een zacht kinkussen.
- Eén doorlopende huid met oogkassen en de exacte oogopening.

Gevonden en gecorrigeerd:
- facetstrepen van de 64-segment loft (opgelost met een subdivide vóór de remesh);
- een platte "doos"-kin;
- een onderlidrand die 1,4 mm dichtviel doordat de snijder niet ver genoeg naar voren liep;
- kinbreedte +2,0 mm na het verzachten (knoop t=0,08 aangepast, nu +1,1 mm).

**PASS 2: identiteit**
- **Ogen:**
  - donkere bovenwimperlijn (apart object; bedekt de 1,8 mm wit boven de iris);
  - iris en pupil als kap op de bolling van de oogbol, in plaats van een platte "sticker";
  - donkere limbusring, zoals in de hero.
- **Wenkbrauwen:** platter tegen het voorhoofd (geen rubberen buis).
- **Neus:**
  - zachte vleugels en een lagere, bredere brug;
  - punt, breedte en projectie blijven spec.
- **Mond:** lippenvolumes in de huid en een dunne, gesloten mondlijn met een minimale mondhoek.
- **Oren:** organische vorm. Een eerste versie was een platte schijf op een steel ("paddenstoel"); die is vervangen door een oorwortel en diepere kommen.

**PASS 3: haarsilhouet**
- Eerste versie: een helm met een dikke voorrand.
- Daarna:
  - dunne kaprand;
  - vier dikke voorlokken, die als "worstjes" lazen en zijn teruggebracht tot drie platte, brede lokken met duidelijke punt;
  - zijclumps boven de oren;
  - een golf omhoog naar Mahirs rechterkant;
  - de kaprand onder de voorlokken geschoven, zodat er geen horizontale rand meer over het voorhoofd loopt.

## 3. Vastgelegde keuzes (binnen de gelockte ranges)

| Keuze | Waarde | Range (spec v1.5.0) | Motivatie |
|---|---|---|---|
| Oorpositie onderkant boven de kin | **0,033 m** | 0,028–0,052 | De hero meet ±0,030 m (onder de mondlijn). De sheet-view meet 0,032. Gekozen is 3 mm boven de laagste hero-meting, zodat het oor niet onder de kaak "hangt". |
| Oorpositie bovenkant | **0,111 m** (volgt uit 78 mm) | 0,106–0,130 | Hero ±0,105 m (onderooglid). |
| Haarbreedte | **0,350 m** (`width_in_range` 0,50) | 0,34–0,36 | Midden van de range. Het haar is 51 mm breder dan de oren (0,299 m). |

De spec is **niet** aangepast. Voorstel voor de eigenaar: neem deze drie waarden bij een lock op als definitief
(bijvoorbeeld spec v1.5.1: `ears.placement_above_chin_m = {bottom: 0.033, top: 0.111}`, `hair.silhouet_width = 0.35`).

## 4. Validatie tegen spec v1.5.0

`validation/mahir_sculpt_head_geometry_report.md`: **45 PASS / 0 WARNING / 0 FAIL** (4 INFO), tolerantie 2 mm.

| Maat | Gemeten | Spec |
|---|---|---|
| Kin / schedeltop / H | 0,858 / 1,118 / 0,260 m | idem |
| Hoofdbreedte zonder / met oren | 225,8 / 299,0 mm | 226 / 299 |
| Kinbreedte | 92,1 mm | 91 (+1,1) |
| Mondbreedte op mondhoogte | 0,997 fw | ≥ 0,93 |
| Breedste wangband | 0,090 m boven de kin | tussen neus en oog |
| Oogopening L/R | 44,33 / 44,32 mm | 44,4 (0,74E) |
| Bovenlid / onderlid t.o.v. iris | +1,8 / +1,7 mm | 0 tot 2 mm |
| Wit boven de iris ná de wimperlijn | 0,0 mm (INFO) | – |
| Neuspunt | 938,4 mm | 939 (−0,65) |
| Neusprojectie / neusbreedte | 25,5 / 39,0 mm | 26 / 39 |
| Diepte neuspunt tot achterhoofd | 264,7 mm | 265 |
| Mondlijn / mondbreedte | spec / 90 mm | 90 |
| Oorhoogte L/R | 78,0 mm | 78 |
| Oor-uitsteek | 36,5 mm | 36 |
| Haartop / haarbreedte | 1,175 / 0,350 m | 1,175 / 0,34–0,36 |
| Haarvolume top / achter | binnen tolerantie | – |
| Laagste voorlok | wenkbrauw-bovenkant + 0,10 H | idem |
| Oren vrij van haar | 0 vertices | 0 |

Meetkanttekeningen:
- **Neusbreedte en gezichtsvlak achter de neus** zijn gemeten vlak vóór het samensmelten. Daarna vloeit de neus in de wangen en is er geen losse neusrand meer.
- **Kin- en hoofdbreedte** zijn gemeten op doorsneden vóór de nek, omdat de nek nu deel is van de huid.

**Spec-bevindingen (niet gewijzigd, alleen gerapporteerd):**
1. **Oorhoek 30°.** In front view zie je de oorschelp onder 60°, dus smal. In de hero lijken de oren opener; dat komt vooral door de camerahoek van de hero. Er is geen reden om de spec te wijzigen, maar het beperkt hoe "groot" de oren in front view lezen.
2. **Mondbreedte 1,5E = 90 mm.** Als gesloten neutrale lijn oogt dat lang. In de hero is de mond een glimlach en daardoor visueel anders. Er is geen conflict, maar het valt op in de neutrale rustvorm.

## 5. Beoordeling per onderdeel

| Onderdeel | Oordeel | Toelichting |
|---|---|---|
| Face shape | **PASS** | Rond kindergezicht, breedst op wanghoogte, zachte overgang naar kin en nek. |
| Cheek volume | **PASS** | Volle wangen, vol op mondhoogte (0,997 fw), vloeiend in de huid. |
| Eyes | **WARNING** | Opening, iris, lidranden en wimperlijn kloppen en het wit boven de iris is opgelost. In grijs verdwijnt de iris (geen corneabolling), en er is geen lidplooi boven het oog. |
| Gaze | **WARNING** | Neutraal en vriendelijk, niet boos of slaperig. Nog iets "wijd open/starend" vergeleken met de zelfverzekerde hero-blik. |
| Brows | **WARNING** | Dikte, lengte en positie zijn spec en ze zijn platter, maar de uiteinden zijn stomp afgesneden; de hero-wenkbrauwen lopen zacht taps. |
| Nose | **WARNING** | Klein, rond, licht opgewipt, met vleugels en een zachte brug. De knop leest nog als een losse bal. |
| Mouth | **WARNING** | Gesloten en neutraal, zonder smirk. De lippen zijn nauwelijks zichtbaar; de mond leest vooral als lijn. |
| Ears | **FAIL** | Hoogte (78 mm), positie, uitsteek en vrij van haar kloppen. De vorm leest als schotel met blobs in plaats van een C-vormig cartoonoor met een duidelijke helix. |
| Jaw / chin | **PASS** | Ronde kinderkaak, klein zacht kinnetje, natuurlijke overgang naar de nek. |
| Hair front | **WARNING** | Drie diagonale voorlokken naar Mahirs rechterkant en geen helmrand meer. De kruin leest als "bloemblaadjes" in plaats van warrige hero-plukken. |
| Hair side | **WARNING** | Korte zijkant, oren vrij, volume omhoog en naar achteren. De zijclumps steken te weinig uit ten opzichte van de hero. |
| Hair back | **FAIL** | Leest als overlappende dakpannen of schubben; geen kort, taps achterhoofd met grote clumps. |
| Child look | **PASS** | Leest duidelijk als een jongen van ±6 jaar. |
| Mahir identity | **WARNING** | In kleur is het een Mahir-achtige jongen (haarkleur, iriskleur, vorm van het gezicht). In grijs is het een generieke cartoonjongen. |
| Overall likeness | **WARNING** | Gezichtsbasis goed; oren, haarvorm en expressiedetails liggen nog duidelijk onder hero-niveau. |

## 6. "Als deze grijze 3D-head zonder naam, kledingkleur of context naast de hero-reference staat, is dit overtuigend dezelfde Mahir?"

**Nee, nog niet overtuigend.** In de kleiversie (`mahir_sculpt_head_v001_clay_vs_hero.png`) kloppen de proporties, het ronde
kindergezicht, de positie van de wenkbrauwen en de verhouding tussen voorhoofd en haar met de hero. Maar de dragers van de
herkenbaarheid ontbreken nog:
- het warrige hero-haar met grote plukken en een golf;
- de C-vormige grote oren;
- ogen met cornea en lidplooi.

Daardoor leest het in grijs als "een cartoonjongen met Mahirs proporties", niet als Mahir zelf.

## 7. Conclusie

**SCULPT HEAD NEEDS CORRECTIONS**

De geometrie voldoet volledig aan de gelockte spec v1.5.0 (45/45). De gezichtsbasis (vorm, wangen, kaak, kin, oogopening,
wimperlijn) is bruikbaar. De correcties die nog nodig zijn, zitten in vorm en detail en niet in de maten:
1. **Oren:** C-vorm met een duidelijk opgerolde helix en een diepe concha, in plaats van een schotel.
2. **Haar achter en kruin:** grote warrige plukken in plaats van dakpannen of blaadjes; kort, taps achterhoofd.
3. **Ogen:** corneabolling (iris zichtbaar in klei), een lichte lidplooi en een zachtere blik.
4. **Wenkbrauwen:** taps toelopende uiteinden.
5. **Neus en mond:** knop beter in de brug laten overlopen en lippen iets leesbaarder maken.

Advies voor de volgende stap: de procedurele aanpak zit voor **oren en haar** aan zijn grens; primitieven samensmelten
geeft geen hero-kwaliteit. Twee realistische routes:
- **Handmatige sculpt-pass in Blender Sculpt Mode** op deze v001-huid (maten blijven via de validator bewaakt);
- **Curve-gebaseerde haarclumps** (bezier-profielen met taper) plus een dedicated oor-basemesh.

Die keuze ligt bij de eigenaar. Er is niet verder gebouwd: geen body-sculpt, retopologie, rigging, facial rig, Malik of animatie.
