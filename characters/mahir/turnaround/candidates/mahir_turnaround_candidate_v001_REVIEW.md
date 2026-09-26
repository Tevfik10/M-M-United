# Review: Mahir turnaround-kandidaat v001

- Bestand: `mahir_turnaround_candidate_v001.webp` (1536 × 1024, lossy WebP; sha256 `e51aef00…5a436`)
- Getoetst aan: `characters/mahir/modeling_spec.yaml` **v1.2.0** (geometrie) en
  `characters/_reference/mm_character_sheet_v001.png` (visuele identiteit)
- Datum: 2026-09-26
- **Eindoordeel: AFGEKEURD als modeling reference.** Bruikbaar als *identity- en ontwerprichting*
  (gezicht front, kleding), **niet** als geometrische referentie voor Blender.

## Meetmethode en onzekerheid

- Gemeten met pixelrasters op de body-views (±440 px hoog) en op vergrote crops van het gezicht en de hand.
- **Schaal:** de totale lengte tot de haartop is gelijkgesteld aan de spec, 1175 mm → 0,3745 px/mm (front view).
  Alle mm-waarden hieronder zijn in die schaal.
- **H** (hoofdhoogte) is afgeleid uit de gezichtsbreedte (0,87 H) en het haarvolume (0,22 H): H ≈ 105–113 px.
  De schedeltop zit onder het haar en is niet direct meetbaar.
- **Meetonzekerheid:** ±2–3 px ≈ ±6–8 mm (±5–10% op kleine onderdelen). Alleen afwijkingen die daar
  duidelijk boven liggen zijn als FAIL gerekend.
- De validator (`validate_turnaround.py`) is **niet** gedraaid: het bestand is één collage van 1536 × 1024 in plaats van
  10 losse canvassen, en faalt dus al op canvasmaat, bestandsformaat en achtergrond.

## Rapport

| # | Onderdeel | Status | Bevinding (gemeten) | Spec |
|---|---|---|---|---|
| 1 | Zelfde character in alle views | **FAIL** | Het gezicht is consistent, maar het **haar wisselt**: front/¾ warrig-golvend, left/right/back en de hele hoofdrij dichte **krullen** | één hero-kapsel in alle views |
| 2 | Gezichtsvorm | **WARNING** | Zacht ovaal met afgeronde kin: klopt. Maar het **onderste gezichtsdeel is te lang**: ooglijn ≈ 0,43 H, neuspunt ≈ 0,28 H, mond ≈ 0,20 H boven de kin | ooglijn 0,37 H, neus 0,20 H, mond 0,12 H |
| 3 | Hoofd/lichaam-verhouding | **FAIL** | Kin → haartop ≈ 367 mm (**+16%**); het lichaam is ≈ 3,7 H hoog | 317 mm; 4,30 H |
| 4 | Totale lengte / landmarks | **FAIL** | Kin 808 mm (−50), schouder ≈ 762 mm (−31), ooglijn ≈ 939 mm (−15); kruis ≈ 367 mm (−10, OK); enkel/schoenhoogte ≈ 105/113 mm (+40/+22). Tussen de views onderling: haartop en vloer binnen ±5 px (OK) | kin 858, schouder 793, oog 954, kruis 377, enkel 65, schoen 91 |
| 5 | Haarvorm en silhouet | **FAIL** | Front benadert de hero-versie. Zij/achter: dichte krullen, grote volumebol achter, **lange bossige nek**, haar tot over de achterkant van de oren. Dat is precies de **afgewezen krullende turnaround-variant** | hero: golvend, plukken omhoog, geen krullen; achter 0,10 H, nek 0,02 H, zijkanten kort |
| 6 | Oren (78 mm) | **PASS** | ≈ 35 px ≈ 0,31–0,33 H (± 78–86 mm), duidelijk uitstekend, vrij van haar in front. Onderkant iets laag (±38 mm boven de kin i.p.v. 52 mm): binnen de meetonzekerheid, wel controleren in de hi-res versie | 78 mm; onderkant 52, bovenkant 130 mm boven de kin |
| 7 | Ogen en iris | **FAIL** | Grootte E ≈ 0,23 H (OK), opening 0,78 E (OK). Maar de **ogen staan te dicht bij elkaar** (≈ 0,72 E), de **blik is naar opzij**, en het linker- en rechteroog zijn ongelijk (±27 vs 23 px). Iris gemeten ≈ `#5B3626` (warmbruin, iets donkerder: acceptabel) | afstand 1,00 E; recht vooruit; symmetrisch; `#6B3A1E` |
| 8 | Neus | **PASS** | Klein, rond, licht opgewipt; breedte ≈ 0,62 E. De hoogte volgt uit punt 2 | 0,65 E |
| 9 | Mond / expressie | **FAIL** | Gesloten, maar met een **smirk/glimlach** in front, ¾ en alle hoofd-views; wenkbrauwen **asymmetrisch** (één opgetrokken) | neutraal, ontspannen, symmetrisch |
| 10 | Schouderbreedte | **FAIL** | Met jack ≈ 254 mm (−11%); het hoofd met oren (≈ 125 px) is **breder dan de schouders** (≈ 95 px) | 286 mm met jack; 260 mm lichaam |
| 11 | Armen en benen | **WARNING** | Arm acromion → vingertop ≈ 430 mm (OK); binnenbeen ≈ 367 mm (OK); nek (kin → schouder) ≈ 0,13 H, te kort | arm 416 mm; binnenbeen 377 mm; nek 0,25 H |
| 12 | Handen / voeten | **FAIL** | Hand ≈ 150–160 mm (**±1,6×**), lange dunne gespreide vingers. Schoen lengte ≈ 0,80 H (OK), maar hoogte ≈ 113 mm (+24%) | hand 94 mm, kort en licht mollig; schoen 195 × 91 mm |
| 13 | Consistentie tussen views | **FAIL** | Haar verschilt (zie 1/5). **¾ is maar ±20–25° gedraaid** (beide ogen en beide oren zichtbaar). Kleding en hoogtes zijn onderling wel consistent | 45°, één kapsel |
| 14 | Orthografisch | **FAIL** | Camera iets **van boven** (bovenkant schoenen zichtbaar, vloervlak met perspectief-schaduw); **zijaanzichten niet 90°** (voorkant jack/rits zichtbaar); schuine vloer-gradient | orthografisch, exact 0/90/180/270/45° |
| 15 | A-pose | **FAIL** | Armen ≈ 55° onder de horizontaal, gestrekt, vingers gespreid (WARNING). **Voeten wijzen naar buiten** en staan niet parallel (FAIL) | 45°, elleboog ±10°, voeten parallel, tenen vooruit |
| 16 | Kleding | **WARNING** | Rood jack met één witte mouwbaan (OK), witte capuchon en koordjes (OK), Turkse maan en ster op zijn linkerborst (OK), witte zoom (OK); broek met één witte streep en cargozakken (OK). Afwijkingen: **manchetten lichtgrijs/wit** i.p.v. donkergrijs; **rits tot de kraag** i.p.v. tot het sternum | manchetten `#5E5E62`; rits tot sternum |
| 17 | Merken / merkachtig | **WARNING** | Geen logo's of tekst op kleding of schoenen (OK). Maar de **sneaker** (wit/rood/zwart, schuine zwarte zijpaneel-vorm, paneelindeling) lijkt sterk op een bekende basketbalsneaker-colorway. Het risico is merkassociatie | eigen M&M-sneaker, geen merkachtige vormen |
| 18 | Overeenkomst met de goedgekeurde Mahir | **WARNING** | Front- en ¾-gezicht zijn **herkenbaar dezelfde Mahir** (ovaal gezicht, dikke wenkbrauwen, grote bruine ogen, uitstekende oren, kleur). Maar het kapsel valt in 3 van de 5 views terug naar de afgewezen variant, en het lagere gezicht en de hoofdgrootte wijken af | sheet-hero + beslissingen |
| T1 | Resolutie | **FAIL** | Body-figuur ±440 px hoog (**15%** van de eis); hoofd-views ±230 px (**12%**) | ≥ 2938 px body; ±1900 px head |
| T2 | Bestandsvorm | **FAIL** | Eén collage met tekst, paletten en detailcrops; **lossy WebP** | 10 losse PNG's op de templates, zonder tekst |
| T3 | Achtergrond / licht | **FAIL** | Grijze gradient ±`#A8A7AA` → donkere vloer, met slagschaduwen | vlak `#C8C8C8`, geen schaduw |

**Totaal:** 2 PASS (oren, neus), 5 WARNING, **14 FAIL**.

## Conclusie

**Technisch niet betrouwbaar genoeg als modeling turnaround.** Dat komt vooral door:
- de resolutie (6–8× te klein);
- het perspectief, en zijaanzichten die niet 90° zijn;
- de verkeerde hoofd/lichaam-verhouding;
- de expressie;
- het inconsistente kapsel.

Ook met een betere resolutie zouden de proporties en het haar in Blender tot een verkeerd model leiden.

**Wat wél waardevol is:**
- het front- en ¾-gezicht als **identity-referentie**;
- de uitwerking van jack en broek (één mouwbaan, één broekstreep, embleem);
- de oorvorm en -grootte.

## Vereiste correcties vóór goedkeuring

**Formaat en techniek**
1. **Lever 10 losse PNG's** (lossless) op de templates: `mahir_body_<view>.png` 2400 × 3200 en
   `mahir_head_<view>.png` 2400 × 2400. Vlakke achtergrond `#C8C8C8`, geen tekst, paletten, detailcrops of schaduw.
2. **Echt orthografisch**, camera op het character gericht zonder bovenaanzicht:
   - geen bovenkant van de schoenen zichtbaar;
   - left en right exact 90° (geen rits of voorkant van het jack zichtbaar);
   - back exact 180°, three_quarter exact 45°.

**Proporties** (op de hulplijnen van de template)
3. **Kleiner hoofd t.o.v. het lichaam:**
   - haartop 1175, schedeltop 1118, ooglijn 954, kin 858 en schouderlijn 793 mm;
   - kin → haartop = 317 mm (nu ≈ 367);
   - het gezicht zelf niet herontwerpen, alleen schalen.
4. **Onderste gezichtsdeel** terug naar de spec (en naar de oorspronkelijke sheet): ooglijn 0,37 H, neuspunt 0,20 H en
   mond 0,12 H boven de kin. De kin dus korter.
5. **Oogafstand 1,0 E** (nu ≈ 0,72 E). Beide ogen even groot.
6. **Schouders breder:** 260 mm (lichaam) en 286 mm met jack. Nek zichtbaar tot 0,25 H (65 mm kin → schouderlijn).
7. **Handen 94 mm** (pols → middelvingertop): korte, licht mollige vingers, ontspannen, niet gespreid.
8. **Schoenhoogte ≤ 91 mm**; enkelgewricht op 65 mm.

**Pose en expressie**
9. **Neutraal gezicht:** mond gesloten en ontspannen zonder smirk, wenkbrauwen symmetrisch in rust,
   blik recht vooruit, beide oogleden gelijk.
10. **A-pose 45°** met elleboog ±10° en handpalmen naar de dijen. **Voeten parallel**, tenen recht vooruit, hele zool op de vloer.

**Haar**
11. **Hero-kapsel in álle views:**
    - warrig-golvend, 7–9 plukken omhoog en naar achteren, 3–4 lokken op het voorhoofd;
    - zijkanten kort, oren helemaal vrij;
    - achterhoofd 0,10 H, **nek kort getaperd (0,02 H)**;
    - **geen krullen of ringlets**, geen bossige nek.

**Kleding en merken**
12. **Manchetten donkergrijs** `#5E5E62`, geribd. **Rits tot het sternum.**
13. **Sneaker herontwerpen:**
    - schuine zwarte zijpaneel-vorm en de bekende basketbal-paneelindeling eruit;
    - witte basis, rode hielkap en rode zijpanelen, zwarte accenten, witte veters;
    - optioneel het M&M-kroontje.
14. **Iris** in een neutrale render op `#6B3A1E` (nu iets donkerder).

**Validatie**
15. Lever `mahir_landmarks.json` mee (sjabloon: `template/mahir_landmarks_expected.json`) en laat
    `validate_turnaround.py --characters mahir` zonder FAIL draaien vóór de visuele review.

## Advies voor de volgende kandidaat

Een collage van AI-beelden haalt de technische eisen (orthografisch, schaal, 2048+ px, identiek kapsel in
elke view) in de praktijk vrijwel nooit in één keer. Kansrijker:
- **per view** werken, direct óp het template (hulplijnen als onderlaag); óf
- route 3: een eenvoudige proportie-blockout op spec-maat renderen, en daaroverheen het gezicht en de kleding van
  deze kandidaat en de sheet overschilderen.

Bij beide routes blijft het front-gezicht van deze kandidaat een bruikbare identity-referentie.
