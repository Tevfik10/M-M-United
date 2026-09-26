# Mahir: face spec recalibration (fase 2B.0)

> **Status:** analyse (2026-09-26), **doorgevoerd in spec v1.5.0** (§7). Nog geen sculpt.
> Vergelijking van `characters/mahir/modeling_spec.yaml` (v1.4.0) met
> `characters/_reference/mm_character_sheet_v001.png`. Primaire bron: de **hero-Mahir**.
>
> Overlay: `characters/mahir/analysis/mahir_face_recalibration_overlay.png`
> (reproduceerbaar via `python3 scripts/analysis_face_overlay.py`).

## 1. Methode

**Bronnen**, gemeten op pixelrasters van 5–9× vergroot:

| Bron | Kenmerken | Rol |
|---|---|---|
| **Hero** | ±240 px gezicht; 18,4° gekanteld (rol), licht gedraaid (yaw), camera iets van onder | Waterpas gedraaid rond het midden tussen de ogen en in dat frame gemeten. **Primaire bron** |
| Expressies "zelfvertrouwen" en "blij" | ±55 px gezicht, bijna frontaal | Controle |
| Candidate v001 front | ±90 px gezicht, frontaal | Controle: het goedgekeurde gezicht |
| Kleine turnaround-front | ±37 px gezicht | De bron waaruit v1.0 grotendeels is afgeleid |

**Normalisatie:**
- De schedeltop zit overal onder het haar, dus H is op geen enkele bron direct meetbaar.
- Alle verhoudingen zijn daarom uitgedrukt in de **gezichtsbreedte op de ooglijn (fw)** of in de **oogbreedte (E)**.
  Die zijn wél betrouwbaar te meten.
- In de spec geldt fw = 0,226 m = 0,87 H en E = 0,060 m.

**Beperkingen:**
- De bron is AI-gegenereerd en niet volledig consistent tussen views.
- De hero heeft perspectief (camera iets van onder, gezicht licht gedraaid).
- Alle referenties lachen; alleen het rustgezicht wordt gemodelleerd.

Een conclusie telt pas als **meerdere onafhankelijke bronnen** hetzelfde laten zien.

## 2. Metingen (genormaliseerd)

| Verhouding | Spec | Hero | Zelfvertrouwen | Blij | Candidate front | Kleine turnaround |
|---|---|---|---|---|---|---|
| E / fw | 0,264 | 0,265 | 0,27 | 0,28 | 0,29 | 0,27 |
| Oogafstand / E | 1,00 | 1,03 | 1,01 | 0,91 | 0,72 | 1,0 |
| Opening / E | **0,64** | **0,71–0,77** | 0,64–0,70 | 0,74–0,75 | 0,77 | – |
| Iris / E | 0,68 | 0,63–0,66 | ±0,65 | 0,65–0,72 | – | – |
| Kin → ooglijn / fw | **0,425** | **0,56** | **0,55** | **0,55** | **0,53** | 0,405 |
| Kin → neuspunt / fw | **0,23** | **0,37** | **0,37** | **0,36** | 0,35 | – |
| Kin → mond / fw | **0,14** | **0,27** | **0,28** | **0,25** | 0,25 | – |
| Wenkbrauwmidden boven ooglijn / E | 0,79 | 0,79 | 0,73 | 0,76 | 0,71 | – |
| Wenkbrauwdikte / E | 0,30 | 0,29 | 0,29 | – | – | – |
| Wenkbrauwlengte / E | 1,20 | 1,31 | 1,35 | – | – | – |
| Neusbreedte / E | 0,65 | 0,77* | 0,73 | 0,69 | – | – |
| Mondbreedte / E | 1,50 (rust) | 1,83 (lach) | 1,93 (lach) | 1,86 (lach) | – | – |
| Gezichtsbreedte op mondhoogte / fw | niet in spec (v003: ±0,73) | **0,95** | **0,95** | **0,99** | – | – |
| Kinbreedte / fw | 0,40 | 0,38 | 0,35 | 0,41 | – | – |
| Oorhoogte / fw | 0,345 | 0,34 | 0,33 | – | – | – |
| Oor bovenkant boven kin / fw | 0,575 | 0,46 | 0,48 | – | – | – |
| Oor onderkant boven kin / fw | 0,23 | 0,12 | 0,14 | – | – | – |
| Breedte met oren / fw | 1,32 | 1,37 | 1,40 | – | – | – |
| Haarbreedte / fw | 1,38 | 1,54–1,67 | ≥ 1,58 (afgesneden) | – | – | – |
| Kin → haartop / fw | 1,40 | ≥ 1,48 (afgesneden) | 1,34 | – | – | – |

\* De hero is iets van onder gefotografeerd, waardoor de neusvleugels breder lijken.

## 3. Feature-tabel

| Feature | Huidige spec | Hero-schatting | Confidence | Keep / change | Reden |
|---|---|---|---|---|---|
| 1. Hoofd breedte/hoogte | H 0,260 m; fw 0,87 H | Niet meetbaar (schedeltop verborgen); kin → haartop 1,34–1,48 fw tegen 1,40 fw | LOW | KEEP | Geen bruikbare meting; het totaal met haar klopt ongeveer |
| 2. Gezichtsbreedte | 0,226 m | Referentie-eenheid; alle breedteverhoudingen consistent | HIGH | KEEP | E/fw, oor/fw en kin/fw kloppen met de spec |
| 3. Wangvolume | Niet vastgelegd (alleen kinbreedte) | Gezicht op mondhoogte 0,95–0,99 fw breed (v003: ±0,73) | MEDIUM | **CHANGE** | Opnemen in de spec: dit bepaalt de bolle kinderwangen |
| 4. Kinbreedte | 0,091 m (0,40 fw) | 0,35–0,41 fw | MEDIUM | KEEP | Past binnen de spreiding |
| 5. Oogbreedte / H | 0,23 H (E/fw 0,264) | E/fw 0,265–0,28 | HIGH (t.o.v. fw) | KEEP | De ogen zijn niet te klein t.o.v. het gezicht |
| 6. Oogopening / E | 0,64 E (v1.4.0) | 0,71–0,77 E (hero); 0,74–0,77 (blij, candidate) | MEDIUM–HIGH | **CHANGE → ±0,74 E** | Te klein; v1.0 (0,78) zat dichter bij de hero. Zie §4 |
| 7. Oogafstand | 1,00 E | 0,91–1,03 E | HIGH | KEEP | Consistent |
| 8. Iris / oog | 0,68 E, gecentreerd, bovenlid 10% | 0,63–0,72 E; bovenlid **raakt** de iris (0–5%), onderlid raakt of bijna | MEDIUM | KEEP iris; **CHANGE** lid-regel | 10% bedekking hoort bij de "zelfvertrouwen"-uitdrukking, niet bij het rustgezicht |
| 9. Ooglijn | 0,096 m boven kin (0,37 H = 0,425 fw) | **0,53–0,56 fw ≈ 0,124 m (0,48 H)** | MEDIUM–HIGH | **CHANGE (+±28 mm)** | Vier bronnen eens (±3%); alleen de kleine turnaround wijkt af, en daaruit is v1.0 afgeleid |
| 10. Wenkbrauwpositie | Midden 0,79 E boven de ooglijn | 0,71–0,79 E | HIGH | KEEP relatief | Schuift mee met de ooglijn. Dikte KEEP; lengte eventueel 1,3 E (MEDIUM) |
| 11. Neusbreedte | 0,65 E (0,039 m) | 0,69–0,73 E | MEDIUM | Optioneel → 0,70 E | Klein verschil (+3 mm) |
| 12. Neusprojectie | 26 mm | Niet meetbaar (geen profiel; hero van onder) | LOW | KEEP | – |
| 12b. Neuspunt-hoogte | 0,052 m boven kin (0,23 fw) | **0,36–0,37 fw ≈ 0,081 m** | MEDIUM–HIGH | **CHANGE (+±29 mm)** | Consistent met punt 9 |
| 13. Mondbreedte | 1,50 E (rust) | 1,83–1,93 E, maar alle bronnen lachen | LOW | KEEP | Het rustgezicht is niet gemeten |
| 13b. Mondhoogte | 0,031 m boven kin (0,14 fw) | **0,25–0,28 fw ≈ 0,059 m** | MEDIUM–HIGH | **CHANGE (+±28 mm)** | Nu ligt de mond vrijwel op de kin |
| 14. Oorhoogte | 78 mm (0,345 fw) | 0,33–0,34 fw | HIGH | KEEP | Klopt |
| 14b. Oorpositie | 0,052–0,130 m boven kin | Bovenkant ±0,105 m (onderooglid), onderkant ±0,030 m (onder de mond) | MEDIUM–LOW | CHANGE (kandidaat) | Twee bronnen; oren liggen ±20–25 mm lager dan de spec |
| 15. Haarvolume boven de schedel | 0,22 H (57 mm) | Niet meetbaar (schedeltop verborgen) | LOW | KEEP | – |
| 16. Haarvolume zijkant | Slapen 31 mm; totaal 1,38 fw (0,312 m) | 1,54–1,67 fw (±0,35–0,38 m); slapen ±50–60 mm voorbij de gezichtsrand | MEDIUM–LOW | CHANGE (kandidaat → ±0,34 m) | In de hero is het haar duidelijk breder dan de oren; in de spec is het nauwelijks breder |
| 17. Gezicht / haar / oren | Oren 1,32 fw; haar 1,38 fw | Oren 1,37–1,40 fw; haar 1,54–1,67 fw | MEDIUM | Oren KEEP; haar zie 16 | – |

## 4. De ogen in detail

- **Oogbreedte klopt.** E is 0,265–0,28 van de gezichtsbreedte; de spec heeft 0,264.
  De ogen zijn dus **niet** te smal t.o.v. het gezicht.
- **Het verschil zit in de verticale opening.**
  - De hero heeft 0,71–0,77 E, "blij" en de candidate 0,74–0,77 E.
  - De spec-waarde van v1.4.0 (0,64 E) is te klein. Mijn tegenstrijdigheid-analyse in v002 ging uit van een iris die gecentreerd
    ligt én voor 10% bedekt wordt. Dat laatste blijkt een uitdrukking ("zelfvertrouwen"), geen rustvorm.
  - In de rustige/blije bronnen **raakt** het bovenlid de iris nauwelijks, en vult de iris bijna de hele opening.
- **Bovendien ligt de ooglijn te laag.** In v003 zitten de ogen daardoor laag in een lang, leeg bovengezicht. Dat versterkt de indruk
  van "kleine ogen" en van een ouder gezicht.

**Waarschijnlijk betere waarden:**
- E = 0,23 H (ongewijzigd);
- opening ≈ **0,74 E**;
- iris ≈ **0,66–0,68 E**, gecentreerd op de ooglijn;
- bovenlid **raakt tot ±5%** van de iris;
- onderlid **net onder** de iris (0–2 mm);
- ooglijn ≈ **0,124 m** boven de kin.

## 5. Oorzaak: A, B of C?

**C: een combinatie, met B als grootste factor.**

- **B, verkeerd afgeleide gezichtsmaten** (spec v1.0 kwam uit de kleine turnaround van ±37 px, en v1.4.0 uit mijn verkeerde
  aanname over de iris):
  - ooglijn, neuspunt en mond liggen **±28 mm te laag** t.o.v. de kin (0,425 in plaats van ±0,55 fw). Tussen mond en kin blijft
    31 mm over, dus met geen enkele vorm kon het onderste gezicht rond en bol worden;
  - de oogopening van 0,64 E is te klein;
  - de spec legt geen breedte van het onderste gezicht vast, waardoor de wangen smal konden blijven;
  - het haar is vrijwel even breed als de oren; in de hero is het duidelijk breder.
- **A, beperkingen van de primitieve vormen** (de eigen stijlkeuzes in het blockout):
  - oogleden, ooghoeken en de overgang wang/oog zijn met ellipsoïden niet charmant te maken;
  - zachte wangvolumes en de pony vragen echt sculpten;
  - de materialen zijn vlak.

Ook met perfecte maten zou v003 nog niet "de" Mahir zijn. Maar met de huidige maten kan ook een goede sculpt niet op
Mahir lijken, omdat de verhoudingen van het gezicht niet kloppen.

## 6. Conclusies

**1. Betrouwbaar (behouden):**
- oogbreedte t.o.v. het gezicht (E/fw);
- oogafstand;
- irisgrootte;
- wenkbrauwen t.o.v. de ogen (positie en dikte);
- oorhoogte;
- breedte met oren;
- kinbreedte;
- gezichtsbreedte;
- neusbreedte (bijna).

**2. Waarschijnlijk verkeerd:**
- de hoogte van ooglijn, neuspunt en mond boven de kin (alle ±28 mm te laag);
- de oogopening van 0,64 E;
- de lid-regel "10% bedekt" als rustvorm;
- het ontbreken van een specificatie voor de wangbreedte;
- de haarbreedte;
- de oorpositie (waarschijnlijk ±20 mm te hoog; minder zeker).

**3. Niet betrouwbaar meetbaar uit de hero:**
- H en de schedeltop;
- het haarvolume boven de schedel;
- de neusprojectie en alle profieldieptes;
- de mondbreedte in rust (alle bronnen lachen);
- de exacte verticale irispositie (hangt af van de uitdrukking);
- hoe ver de oren uitsteken.

**4. Advies vóór het sculpten** (voorstel spec v1.5.0, **nog niet toegepast**; chin, H, schedeltop, haartop, E, fw,
oorhoogte en lichaam blijven gelijk):

| Wijziging | Nu | Voorstel |
|---|---|---|
| Ooglijn boven kin | 0,096 m | **0,124 m** (0,55 fw) |
| Neuspunt boven kin | 0,052 m | **0,081 m** (0,36 fw) |
| Mond boven kin | 0,031 m | **0,059 m** (0,26 fw) |
| Wenkbrauwen | Midden 0,79 E boven de ooglijn | Zelfde relatie; schuift ±28 mm mee |
| Oogopening | 0,64 E | **0,74 E** |
| Lid-regel | Bovenlid 10% iris | Bovenlid raakt de iris tot ±5%; onderlid 0–2 mm onder de iris |
| Onderste gezicht | – | **Nieuw:** breedte op mondhoogte ≥ 0,93 fw; breedste punt tussen neus- en ooghoogte |
| Oren (kandidaat) | 0,052–0,130 m | ±0,030–0,108 m (hoogte 78 mm blijft) |
| Haarbreedte (kandidaat) | 0,312 m | ±0,34 m; slapen ±45–50 mm |
| Optioneel | – | Wenkbrauwlengte 1,3 E; neusbreedte 0,70 E |

**Gevolg bij invoeren:**
- de body-landmarks `eye_line`, `nose_tip` en `mouth_line` veranderen (+28/29 mm; kin en schedeltop niet);
- de templates en validators worden opnieuw gegenereerd;
- het voorlok-anker schuift mee met de wenkbrauwen;
- het voorhoofd tussen wenkbrauw en schedeltop wordt ±28 mm kleiner, wat past bij de hero (voorhoofd grotendeels
  achter de pony).

## 7. Besluit en uitvoering: spec v1.5.0 (2026-09-26)

**Door de eigenaar vastgesteld:**

| Veld | v1.4.0 | v1.5.0 |
|---|---|---|
| `eyes.eye_line_above_chin` / landmark `eye_line` | 0,096 m / 0,954 | **0,124 m / 0,982** |
| `nose.tip_above_chin` / landmark `nose_tip` | 0,052 m / 0,910 | **0,081 m / 0,939** |
| `mouth.center_above_chin` / landmark `mouth_line` | 0,031 m / 0,889 | **0,059 m / 0,917** |
| `eyes.opening_height` | 0,64 E | **0,74 E** |
| `eyes.lids_rest` (nieuw) | bovenlid 10% iris | bovenlid raakt, max 5% overlap, max 2 mm spleet; onderlid 0–2 mm |
| `eyes.brows.gap_above_eye` | 0,32 E | **0,27 E** (t.o.v. de 0,74 E-opening) |
| `eyes.brows.center_above_eye_line` (nieuw) | – | **0,79 E**: de wenkbrauwen schuiven mee (+28 mm) |
| `eyes.brows.length` | 1,20 E | **1,30 E** (optioneel; aangenomen) |
| `face_shape.lower_face_width_at_mouth_min_fw` (nieuw) | – | **0,93** |
| `face_shape.widest_cheek_between` (nieuw) | – | `[nose_tip, eye_line]` |
| `ears.placement_provisional_range_m` (nieuw) | – | onderkant 0,028–0,052, bovenkant 0,106–0,130 (voorlopig; hoogte 78 mm definitief) |
| `hair.silhouet_width_range_m` (vervangt `silhouet_width`) | 1,20 H = 0,312 m | **0,34–0,36 m** (visuele range, hero leidend) |

**Optionele wijzigingen, getoetst:**
- **Neusbreedte 0,70 E: niet aangenomen.** De frontale bronnen geven 0,69 en 0,73 E. De winst (+3 mm) is even groot als de
  meetonzekerheid op deze kleine koppen (±5%), en de hero-waarde (0,77) is door de camerahoek opgeblazen.
- **Wenkbrauwlengte 1,30 E: aangenomen.** Twee onafhankelijke bronnen (1,31 en 1,35 E) liggen duidelijk boven 1,20 E.

**Ongewijzigd:**
- lengte, H, schedeltop, kin en haartop;
- lichaam, schouders, armen, benen, handen en voeten;
- E/fw, iris 0,68 E, oogafstand, oorhoogte 78 mm, kinbreedte en gezichtsbreedte.

**Bevinding (klein, geen FAIL): de lid-regels passen maar net.**
- Met E, iris (0,68 E) en opening (0,74 E) vast is er 3,6 mm speling tussen iris en leden.
- Met de iris gecentreerd op de ooglijn wordt dat **1,8 mm boven en 1,8 mm onder**. Het onderlid voldoet (0–2 mm).
- "Het bovenlid raakt" wordt benaderd met een spleet van 1,8 mm. In de spec is dat vastgelegd als "max 2 mm spleet".
- In het blockout geeft dat een smal wit randje boven de iris. In de sculpt dekt een dikkere lidrand met wimperlijn dit af.

**Uitvoering en consistentie:**
- `mm_spec.py` (helpers `hair_width_m`, `ear_placement_m`), templates opnieuw gegenereerd (generator v1.3.0).
- `validate_mahir_geometry.py` v2.1.0, met nieuwe checks:
  - rustvorm van de leden;
  - wenkbrauwmidden t.o.v. de ooglijn;
  - breedte van het onderste gezicht op mondhoogte en de plek van de breedste wangband (via doorsnedes);
  - haarbreedte binnen de range en breder dan de oren;
  - oren binnen de voorlopige range.
- `tests/test_turnaround.py`: +7 consistentietests. Ze controleren of de landmarks gelijk zijn aan kin + afstand boven de kin,
  de verticale volgorde van de gezichtsdelen, de wenkbrauwrelatie, of de iris in de opening past volgens de lid-regels,
  of de oor-range de hoogte behoudt, of het haar breder is dan de oren, en of de gelockte waarden ongewijzigd zijn.

## 8. Sanity check: blockout v003.5 (`iterations/v003_5_face_recalibrated/`)

Hetzelfde blockout als v003, alleen met de nieuwe face-spec. De style is uitsluitend opnieuw getimed naar de nieuwe hoogtes.
- **Geometrie:** 86 PASS · 0 WARNING · 0 FAIL.
- **Tests:** 25/25 plus de blockout-test.
- **Overlay:** `characters/mahir/analysis/mahir_face_recalibration_overlay_v1_5.png`. De spec-lijnen voor ooglijn,
  wenkbrauw, neus en mond vallen nu samen met de gemeten hero-lijnen (kin → oog 0,55 fw spec tegen 0,56 hero;
  kin → mond 0,26 tegen 0,27).
- **Vergelijking:** `iterations/v003_5_face_recalibrated/renders/mahir_v003_vs_v003_5_vs_reference.png`.

| Onderdeel | v003 | v003.5 | Toelichting |
|---|---|---|---|
| Gezicht (opbouw) | WARNING | PASS | De verdeling voorhoofd / ogen / neus / mond / kin volgt nu de hero |
| Oogpositie | FAIL (±28 mm te laag) | PASS | Ogen onder een kort voorhoofd, direct onder de pony, zoals in de hero |
| Ooggrootte/opening | WARNING | WARNING | Opening klopt (0,74 E) en de ogen lezen ronder en opener; zonder wimperlijn en donkere lidrand lezen ze nog kleiner dan in de hero |
| Blik | WARNING | WARNING | Neutraal; door de 1,8 mm wit boven de iris iets "open/starend" in plaats van zelfverzekerd |
| Neuspositie | FAIL | PASS | Midden in het onderste gezicht |
| Mondpositie | FAIL (vrijwel op de kin) | PASS | Met een volle kinpartij eronder |
| Wangverhouding | WARNING | PASS | Breedte op mondhoogte 0,98 fw; breedste band tussen neus en oog |
| Kinderuitstraling | PASS | PASS | Duidelijk jong; het ronde, volle onderste gezicht helpt |
| Overall Mahir-likeness | FAIL | WARNING | De opbouw van het gezicht klopt nu; de identiteit (ogen, pony, lidvorm, charme) vraagt sculpt |

**Conclusie:** v1.5.0 is aantoonbaar een betere basis dan v1.4.0. De verhoudingen vallen samen met de hero-metingen,
en alle gezichtsdelen staan waar ze in de hero staan. **FACE SPEC READY FOR SCULPT.**

**Alleen nog met sculpting op te lossen:**
- oogleden met dikte, wimperlijn en ooghoeken;
- de zelfverzekerde lidstand;
- zachte wangovergangen en de lachplooi-aanzet;
- de kleine, ronde, opgewipte neus als één vorm met het gezicht;
- lokken met echte golf en overlap, en de schuine pony;
- oorvorm (helix/concha) en de definitieve oorpositie binnen de range;
- de haarbreedte binnen 0,34–0,36 m, visueel tegen de hero.
