# Modeling Turnaround Spec: Mahir & Malik

> **Doel:** de exacte eisen voor de *definitieve* modeling-turnaround. Die turnaround wordt de
> referentie in Blender (image-planes in orthografische views) voor het bouwen van de master characters.
>
> **Status:** spec **v1.0 gelockt** (2026-09-24); v1.1.0 voegt additief enkelhoogte, turnaround-instellingen en toleranties toe;
> **v1.2.0** (2026-09-25) legt de oorhoogte numeriek vast en bevestigt de overige open punten. Geen andere proportie is gewijzigd.
> **v1.3.0** (2026-09-26): schoudergewricht = gewrichtscentrum, één armstraal onder de schouderlijn (optie A);
> elleboog en pols worden daarvan afgeleid. Geen v1.0-lichaamsmaat gewijzigd. Zie `MAHIR_BLOCKOUT.md` §9.
> **v1.4.0** (2026-09-26, Mahir): zichtbare oogopening 0,64 E (iris 0,68 E gecentreerd, bovenlid 10% iris,
> onderlid net onder de iris). Wenkbrauw-afstand herschreven naar 0,32 E: absolute positie ongewijzigd.
> **v1.5.0** (2026-09-26, Mahir): **face-recalibratie** naar de hero (`MAHIR_FACE_SPEC_RECALIBRATION.md`):
> ooglijn, neus en mond ±28 mm hoger boven de kin; opening 0,74 E; rustvorm-oogleden; onderste gezicht ≥ 0,93 fw;
> wenkbrauwlengte 1,30 E; oorpositie en haarbreedte als voorlopige range. Lichaam, H, kin, schedel- en haartop ongewijzigd.
> Templates en validator: [`TURNAROUND_TEMPLATES.md`](TURNAROUND_TEMPLATES.md).
>
> **Source of truth:** `modeling_spec.yaml` voor alle maten (bij een maatconflict wint de YAML);
> de character sheet / goedgekeurde character reference voor gezicht, uitstraling, haar en identity.
>
> **Machineleesbare bron:** `characters/mahir/modeling_spec.yaml` en `characters/malik/modeling_spec.yaml`.
> Bij verschil tussen dit document en de YAML is de **YAML leidend**.

---

## 0. Uitgangspunten en genomen beslissingen

| | Beslissing (eigenaar, 2026-09-24) |
|---|---|
| Bron | `characters/_reference/mm_character_sheet_v001.png` blijft de visuele source of truth |
| Leidend voor gezicht/hoofd | hero-afbeelding + close-up portretten + expressies (hoogste resolutie) |
| Leidend voor silhouet/outfit | de bestaande turnaround, gecorrigeerd met de beslissingen hieronder |
| Mahir: haar | **hero-versie**: warrig/golvend met plukken omhoog, **niet** de krullende turnaround-versie |
| Mahir: sproeten | **nee** |
| Mahir: rugzak | rood met Turkse vlag (accessoire; **niet** in de modeling-turnaround) |
| Mahir: broek | **met** witte zijstreep |
| Mahir: iris | **warmbruin** |
| Malik: lengte | **0,87×** Mahir |
| Malik: iris | **amber**, iets lichter dan Mahir |
| Malik: haar | ronde, dichte kastanjebruine krullen = kern-identiteitskenmerk |
| Merken | **geen** bestaande sportmerken of merkachtige logo's; eigen kleding |
| Werkwijze | zelf stap voor stap in Blender; (nog) geen externe 3D-artist |

**Merkcorrectie in het ontwerp:** de sheet toont op Mahirs jack **drie parallelle witte mouwstrepen**,
en die zijn merkachtig. In het eigen M&M-ontwerp wordt dat **één brede witte mouwbaan**. De broek
krijgt **één** witte zijstreep. Swoosh-achtige logo's op schoenen en sportshirts vervallen. Een optioneel
eigen merkteken is het kleine **M&M-kroontje** dat al op de sheet staat.

---

## 1. Maatsysteem

Alle maten zijn uitgedrukt in:

- **H** = hoofdhoogte: kin tot schedeltop, **zonder haar**.
- **E** = oogbreedte: binnen- tot buitenooghoek in front view (voor gezichtsdetails).
- **meters**: Blender-eenheden (1 BU = 1 m), zodat rig, physics en camera's realistisch schalen.

| | Mahir | Malik | Verhouding |
|---|---|---|---|
| H (hoofdhoogte) | 0,260 m | 0,255 m | 0,98 (hoofden bijna even groot) |
| Lengte tot schedeltop | **4,30 H = 1,118 m** | **3,82 H = 0,974 m** | **0,87** ✔ |
| Lengte tot haartop | 1,175 m | 1,038 m | 0,88 |

Het lengteverschil zit dus vooral in het **lichaam**, niet in het hoofd. Dat klopt met echte kinderen van 4 en 6 jaar
en met de hero-afbeelding.

> De maten zijn gemeten op de sheet (turnaround + hero). Door de lage resolutie is de meetonzekerheid ±5%.
> Daarna zijn ze afgerond tot één consistent stelsel waarin alle segmenten optellen tot de totale lengte.
> Vanaf nu is dit stelsel leidend, niet de oude sheet.

---

## 2. Maatvoering per character (samenvatting van de YAML)

### 2.1 Lichaamsverhoudingen (verticaal)

| Segment | Mahir (H) | Malik (H) |
|---|---|---|
| Hoofd (schedeltop → kin) | 1,00 | 1,00 |
| Kin → schouderlijn (nek) | 0,25 | 0,17 |
| Schouderlijn → kruis | 1,60 | 1,40 |
| Kruis → vloer (binnenbeen incl. zool) | 1,45 | 1,25 |
| **Totaal** | **4,30** | **3,82** |

**Landmarks vanaf de vloer (m):**

| Landmark | Mahir | Malik |
|---|---|---|
| Knie | 0,187 | 0,153 |
| Kruis | 0,377 | 0,319 |
| Schouderlijn | 0,793 | 0,676 |
| Kin | 0,858 | 0,719 |
| Mondlijn | **0,917** (v1.5.0; was 0,889) | 0,760 |
| Neuspunt | **0,939** (v1.5.0; was 0,910) | 0,785 |
| Ooglijn | **0,982** (v1.5.0; was 0,954) | 0,821 |
| Schedeltop | 1,118 | 0,974 |
| Haartop | 1,175 | 1,038 |

### 2.2 Hoofdmaten

| | Mahir | Malik |
|---|---|---|
| Breedte zonder oren | 0,87 H (0,226 m) | 0,95 H (0,242 m) |
| Breedte met oren | 1,15 H | 1,09 H |
| Diepte neus → achterhoofd | 1,02 H | 1,05 H |
| Kinbreedte | 0,35 H | 0,45 H |
| Nek (zichtbaar / breedte) | 0,25 H / 0,40 H | 0,17 H / 0,42 H |

### 2.3 Gezichtsvorm

- **Mahir:** zacht ovaal, smaller onderaan, afgeronde kin met een lichte kaaklijn. De wangen zijn gevuld maar niet babyrond. Hoog, breed voorhoofd. Langer en smaller dan Malik.
- **Malik:** rond, met het breedste punt **laag** (bolle peuterwangen). Zachte kleine kin zonder kaaklijn, kort onderste gezichtsdeel.

### 2.4 Ogen

| | Mahir | Malik |
|---|---|---|
| Ooglijn boven kin | **0,124 m = 0,477 H** (v1.5.0; was 0,37 H) | 0,40 H |
| Oogbreedte E | 0,23 H (0,060 m) | 0,22 H (0,056 m) |
| Zichtbare oogopening | **0,64 E** (v1.4.0; was 0,78 E), bovenlid bedekt 10% iris | 0,95 E, bijna rond, wijd open |
| Afstand tussen de ogen | 1,00 E | 1,05 E |
| Iris / pupil | 0,68 E / 0,45 iris | 0,72 E / 0,45 iris |
| Iriskleur | **warmbruin** `#6B3A1E` | **amber** `#A0622A` |
| Bovenlid in rust | bedekt ±10% van de iris | raakt de iris net |
| Wenkbrauw | **dik** (0,30 E), lengte **1,30 E** (v1.5.0), binnenkant ±8° omlaag, `#1E0F0A`; midden altijd **0,79 E** boven de ooglijn (schuift mee) | **dun** (0,15 E), geboogd, hoog, `#6A3218` |

Maliks ogen ogen groter door hun **hoogte en ronde vorm**, niet door extra breedte.
Beide krijgen aparte oogbollen met cornea voor catchlights, zodat die niet geschilderd hoeven te worden.

### 2.5 Neus

| | Mahir | Malik |
|---|---|---|
| Breedte | 0,65 E | 0,70 E |
| Neuspunt boven kin | **0,081 m = 0,312 H** (v1.5.0; was 0,20 H) | 0,26 H |
| Projectie | 0,10 H | 0,07 H |
| Vorm | klein, rond, licht opgewipt | klein, rond, breder en platter |

### 2.6 Mond

| | Mahir | Malik |
|---|---|---|
| Breedte in rust | 1,50 E | 1,60 E |
| Midden boven kin | **0,059 m = 0,227 H** (v1.5.0; was 0,12 H) | 0,16 H |
| **In de turnaround** | **gesloten, neutraal** | **gesloten, neutraal** |
| Signatuur (later als shape key) | scheve smirk, rechtermondhoek omhoog | brede open lach met boventanden |

### 2.7 Oren

| | Mahir | Malik |
|---|---|---|
| Hoogte (**definitief**, v1.2.0) | **78 mm** (0,30 H) | **61 mm** (0,24 H) |
| Plaatsing boven de kin | standaard 52–130 mm; **voorlopige range** onderkant 28–52 mm (v1.5.0, hoogte 78 mm blijft) | onderkant 66 mm (neuspunt-hoogte), bovenkant 127 mm |
| Uitsteken | 0,14 H, **30°** | 0,07 H, 15° |
| Zichtbaarheid | **altijd volledig vrij** | bovenkant onder de krullen, oorlel zichtbaar |
| Identity | relatief groot en uitstekend: **belangrijk identity feature** | duidelijk **minder prominent** dan bij Mahir |

De numerieke oorhoogte is leidend. Er is geen anatomisch anker meer dat voorschrijft dat het oor exact van
ooglijn tot neuspunt loopt. De onderkant ligt op neuspunt-hoogte en de bovenkant volgt uit de hoogte
(bij Mahir tussen bovenooglid en wenkbrauw, bij Malik ongeveer op bovenooglid-hoogte).

### 2.8 Haarvolume en silhouet

| Volume buiten de schedel (H) | Mahir | Malik |
|---|---|---|
| Bovenop | 0,22 | 0,25 |
| Slapen (per kant) | 0,12 | 0,18 |
| Achterhoofd | 0,10 | 0,15 |
| Boven de oren | 0,03 (kort) | 0,10 (over de oren) |
| Nek | 0,02 (getaperd) | 0,08 (krullen) |
| Breedste punt haar (front) | **0,34–0,36 m** (v1.5.0, visuele range; hero leidend) | 1,32 H |

- **Mahir, hero-versie:** 7–9 dikke taps toelopende plukken omhoog en naar achteren; 3–4 lokken schuin over het voorhoofd;
  3–5 flyaways. Golvend, **geen krullen**. Silhouet: **puntig en onregelmatig**. Kleur `#2A1710` / highlight `#5A3524`.
- **Malik:** 45–60 dichte spiraalkrul-clumps (Ø ±0,06 H), rondom tot in de nek en over de oren; 3–5 krullen op het voorhoofd.
  Silhouet: **rond als een bol, met een hobbelige rand**. Kleur `#6A2E12` / highlight `#A5552A`.

### 2.9–2.12 Handen, schoenen, schouders, ledematen

| | Mahir | Malik |
|---|---|---|
| Hand (pols → middelvingertop) | 0,36 H (0,094 m) | 0,30 H (0,077 m) |
| Handpalmbreedte | 0,18 H | 0,16 H |
| Vingers | 5, kort, licht mollig | 5, kort, mollig, knokkelkuiltjes |
| Schoen lengte / breedte | 0,75 H (0,195 m) / 0,30 H | 0,66 H (0,168 m) / 0,29 H |
| Schoen hoogte / zool | 0,35 H / 0,08 H | 0,32 H / 0,08 H |
| Schouderbreedte (lichaam) | 1,00 H (0,260 m) | 0,95 H (0,242 m) |
| Schouder met kleding | 1,10 H (jack) | 1,12 H (hoodie) |
| Taille / heupen | 0,78 H / 0,85 H | 0,88 H / 0,90 H |
| Arm totaal | 1,60 H | 1,40 H |
| Bovenarm / onderarm / hand | 0,66 / 0,58 / 0,36 H | 0,58 / 0,52 / 0,30 H |
| Hangende arm, vingertoppen op | kruishoogte | kruishoogte |
| Binnenbeen incl. zool | 1,45 H (0,377 m) | 1,25 H (0,319 m) |
| Knie boven vloer | 0,72 H | 0,60 H |

Schoenen zijn bewust **stylized iets overmaats**, zoals op de sheet.

### 2.13 Kleurcodes

Hieronder staan **albedo-startwaarden**. De gemeten sheet-kleuren zijn *gerenderde* kleuren onder warm licht.
In look-dev passen we de albedo aan totdat een neutrale studiorender de gemeten waarden benadert.

| Onderdeel | Mahir | Malik |
|---|---|---|
| Huid | `#E3A27C` | `#EBAE88` (fractie lichter/rozer) |
| Wangblos | `#E0735F` | `#E67A66` |
| Lippen | `#D98A70` | `#E5957C` |
| Sclera | `#F4EFEA` | `#F4EFEA` |
| Iris (ring / hoofd / gloed) | `#3A1D0E` / `#6B3A1E` / `#8E5428` | `#5A3212` / `#A0622A` / `#C8873C` |
| Wenkbrauwen | `#1E0F0A` | `#6A3218` |
| Haar (basis / highlight) | `#2A1710` / `#5A3524` | `#6A2E12` / `#A5552A` |
| Hoofdkleur kleding | rood `#C8201A` | geel `#F7B81E` |
| Secundair | wit `#F2EFE9`, grijs `#5E5E62` | ribgeel `#E9A812`, wit `#F2EFE9` |
| Broek | `#2A1E1B` + witte streep | `#2E2320` |
| Schoen | wit `#F3F1EC`, rood `#C8201A`, zwart `#1A1A1C` | wit `#F3F1EC`, navy `#1F2F6B`, blauw `#2D5BD0` |

### 2.14 Kledingdetails: modeling-outfit

In de turnaround draagt ieder character zijn **standaardoutfit, zonder één los accessoire**.

**Mahir: `default_red`**
- **Jack:** rood trainingsjack met capuchon, rits dicht tot het sternum.
  - Witte gevoerde capuchon plat op de schouders, 2 witte koordjes tot borsthoogte.
  - **Eén** brede witte baan (±0,10 H) aan de buitenkant van elke mouw.
  - Donkergrijze geribde manchetten, witte geribde zoom.
  - **Witte Turkse maan + ster op Mahirs linkerborst** (in front view rechts in beeld), Ø ±0,22 H.
- **Broek:** donkere cargo-jogger, elastische tailleband, geribde enkelboorden.
  - **Eén** witte streep (±0,04 H) ononderbroken langs de buitennaad.
  - Cargozak iets vóór de naad, zodat de streep vrij blijft.
- **Schoenen:** eigen M&M-sneaker; wit met rode hielkap en zijpanelen, zwarte accenten, witte veters, lichte zool. Geen merk.

**Malik: `default_yellow`**
- **Hoodie:** gele pull-over hoodie zonder rits, ruim.
  - Capuchon plat op de rug, 2 witte koordjes, kangoeroezak.
  - Geribde manchetten en zoom in iets donkerder geel.
  - **Generieke zwart-witte voetbal** (eigen tekening) gecentreerd op de borst, Ø ±0,40 H.
- **Broek:** donkere cargo-jogger zonder streep, cargozakken met klep, valt licht over de enkelboord.
- **Schoenen:** eigen M&M-peutersneaker; wit met navy hielkap en panelen, koningsblauwe accenten. Klittenband mag. Geen merk.

**Niet in de turnaround:** rugzakken, losse bal, petten, horloges, sieraden, alle andere losse accessoires.

### 2.15 Wat NOOIT mag veranderen

**Mahir**
1. Warrig-golvend, zeer donkerbruin haar met plukken omhoog en lokken op het voorhoofd (hero-versie). Het silhouet is puntig, nooit rond, nooit krullen.
2. Grote, ronde, 30° uitstekende oren, altijd vrij van haar.
3. Dikke, donkere, vrij rechte wenkbrauwen.
4. Zacht ovaal gezicht (smaller dan Malik), afgeronde kin.
5. Grote warmbruine ogen met een licht zwaar bovenlid.
6. Klein, rond, opgewipt knopneusje.
7. Huidtint met wangblos, **geen sproeten**.
8. Lichaamsverhouding 4,30 H; referentielengte 1,118 m.
9. **Rood** als primaire kleur in elke outfit.

**Malik**
1. Ronde bol dichte kastanjebruine krullen: rond silhouet met hobbelige rand; krullen op voorhoofd, in de nek en over de oren.
2. Rond peutergezicht, breedste punt laag, bolle wangen.
3. Grote ronde, wijd open ogen met **amber** iris.
4. Dunne, geboogde, lichtbruine wenkbrauwen, hoog boven het oog.
5. Klein, breed, plat knopneusje.
6. Huidtint met wangblos (een fractie lichter/rozer dan Mahir).
7. Lichaamsverhouding 3,82 H; lengte **0,87× Mahir**; korte nek, mollige ledematen, lichte peuterbuik.
8. **Geel** als primaire kleur in elke outfit.

**Beide:** geen merken of merkachtige logo's.

---

## 3. Leveringseisen voor de turnaround-afbeeldingen

### 3.1 Views

Per character **twee sets**: full-body én head. Het hoofd heeft in een full-body-view maar ±500 px,
en dat is te weinig om het gezicht nauwkeurig te modelleren.

| # | View | Rotatie character | Richting in beeld |
|---|---|---|---|
| 1 | `front` | 0° | kijkt recht in de lens |
| 2 | `left` | 90° | **linkerkant** van het character zichtbaar, neus wijst naar **links** in beeld (= Blender *Right* view, Numpad 3) |
| 3 | `right` | 270° | rechterkant zichtbaar, neus wijst naar **rechts** in beeld (= Blender *Left* view, Ctrl+Numpad 3) |
| 4 | `back` | 180° | achterkant (= Blender *Back* view, Ctrl+Numpad 1) |
| 5 | `three_quarter` | 45° | linkerwang naar camera, neus wijst schuin links in beeld |

- **Full-body set:** alle 5 views.
- **Head set:** ook alle 5 views (front, left, right, back, three_quarter): het hoofd en de bovenkant van de schouders.

Beide zijkanten worden apart geleverd, omdat Mahirs vlag-embleem en haarlokken asymmetrisch zijn.

### 3.2 Projectie

- **Orthografisch, zonder perspectief.** Verticale lijnen blijven verticaal en parallel. In de side view
  ligt de schoenzool als één rechte lijn. Links en rechts zijn exact even groot.
- Camerahoogte is irrelevant bij orthografisch. Het character staat recht, met de horizon op de ooglijn.

### 3.3 Canvas en schaal (identiek voor Mahir en Malik)

Beide characters staan op **dezelfde schaal en dezelfde vloerlijn**. Dan kloppen de onderlinge
verhoudingen automatisch en kunnen de beelden direct naast elkaar in Blender.

| | Full-body set | Head set |
|---|---|---|
| Canvas per view | **2400 × 3200 px** | **2400 × 2400 px** |
| Schaal | **2,5 px/mm** (0,4 mm/px) | **6 px/mm** |
| Vloerlijn / kinlijn | vloer op **y = 3050** | kin op **y = 2150** |
| Horizontaal midden | x = 1200 (middellijn lichaam) | x = 1200 (middellijn gezicht) |
| Mahir hoogte in beeld | 2938 px (tot haartop) ✔ ≥ 2048 | kin → haartop 1902 px |
| Malik hoogte in beeld | 2595 px (tot haartop) ✔ ≥ 2048 | kin → haartop 1914 px |

**Hulplijnen full-body:** de exacte waarden (inclusief elleboog, pols en enkel) staan in
`characters/<naam>/turnaround/template/<naam>_turnaround_template.json` en in [`TURNAROUND_TEMPLATES.md`](TURNAROUND_TEMPLATES.md) §3.
Die gegenereerde waarden zijn leidend. (Een eerdere handmatige tabel hier week door afronding soms 1 px af.)

De hulplijnen moeten in **alle views** van één character op exact dezelfde y liggen. Tolerantie ±0,5% (±15 px).

### 3.4 Pose: neutrale A-pose

- **Staan:** rechtop, gewicht gelijk verdeeld, heupen en schouders recht.
- **Voeten:** **parallel**, tenen recht vooruit, de afstand tussen de voetmiddens is gelijk aan de heupbreedte. Hele zool op de vloer.
- **Armen:** **45° onder de horizontaal** (dus los van het lichaam), elleboog ±10° gebogen, handpalmen naar beneden/binnen.
  De vingers zijn ontspannen en licht gekromd, de duim staat ±30° naar voren. Kleding hangt niet over de handen.
- **Hoofd:** recht, niet gekanteld of gedraaid; kijkt recht vooruit (in side views ook recht vooruit, niet naar de camera).
- **Gezicht volledig ontspannen:**
  - mond gesloten, lippen licht op elkaar;
  - ogen open in rustpositie, met de ooglidwaarden uit §2.4;
  - wenkbrauwen neutraal;
  - **geen** smirk, **geen** lach, **geen** expressie.
- **Geen** dynamische pose, **geen** contrapposto, **geen** handen in de zij of in de zakken.
- **Kleding:** in rust, niet opwaaiend. Capuchon plat, koordjes hangen recht naar beneden.

### 3.5 Licht en achtergrond

| | Eis |
|---|---|
| Achtergrond | effen neutraal grijs **`#C8C8C8`**, geen verloop, geen vloer, geen slagschaduw |
| Key | groot softbox, 45° links-voor, iets boven ooghoogte, neutraal wit **5500 K** |
| Fill | rechts-voor, 50% van de key |
| Rim | zacht, van achteren, 30% |
| Overig | geen gekleurd licht, geen harde schaduwen, geen bloom/DoF/vignet/kleurgrading |
| Kleur | sRGB; kleuren moeten de albedo's uit §2.13 zo dicht mogelijk benaderen |

### 3.6 Bestandsformaat en naamgeving

- **PNG**, sRGB, 8-bit, zonder transparantie (zodat het achtergrondgrijs meetbaar is).
- **Geen** tekst, labels, watermerk of logo in de views zelf.
- Locatie en naamgeving: zie [`TURNAROUND_TEMPLATES.md`](TURNAROUND_TEMPLATES.md) §1 en §6:
  `characters/<naam>/turnaround/final/<naam>_<body|head>_<front|left|right|back|three_quarter>.png`
  + `<naam>_landmarks.json`.

---

## 4. Hoe maken we de turnaround? (advies, nog niet uitvoeren)

Drie routes, in volgorde van voorkeur:

1. **Aanbevolen: sjabloon + tekenen/overschilderen.**
   - Ik genereer met een script **lege canvassen met exact de hulplijnen** uit §3.3.
   - Daarop worden de views getekend of overgeschilderd in Krita (gratis), met de sheet ernaast.
   - Het meeste werk, maar de meeste controle over het gezicht.
2. **AI-beeldgeneratie met de sheet als referentie, daarna correctie.** Sneller, maar AI-turnarounds hebben precies de fouten die we
   al zagen: perspectief, verschuivende proporties, een ander haar per view. Dat móét daarna handmatig worden
   gecorrigeerd op het sjabloon. Het gezicht mag niet "opnieuw geïnterpreteerd" worden.
3. **Blockout-render.** Eerst een grove 3D-blockout in Blender op deze maten, die orthografisch renderen,
   en daarop het detail schilderen. De proporties kloppen dan per definitie; het gezicht blijft handwerk.

In alle routes geldt: **de sheet-hero en de portretten zijn de rechter** voor het gezicht.

---

## 5. Acceptatiecriteria (gate G2)

Een turnaround is pas goedgekeurd als **alle** punten kloppen:

**Automatisch te controleren:** `scripts/turnaround/validate_turnaround.py` (zie `TURNAROUND_TEMPLATES.md` §6).
- [ ] Canvasmaten, bestandsnamen en achtergrondkleur `#C8C8C8` (±3 per kanaal) kloppen.
- [ ] Hulplijnen: haartop, schedeltop, ooglijn, kin, schouder, kruis, knie en vloer liggen in alle views binnen ±15 px van de tabel.
- [ ] Hoogte tot schedeltop: Malik / Mahir = 0,87 (±0,01).
- [ ] Left en right zijn even groot en uitgelijnd (±0,5%, gespiegelde IoU ≥ 0,85).
- [ ] Silhouettest: Mahir en Malik zijn in silhouet duidelijk verschillend; Mahirs haar puntig, Maliks haar rond.
- [ ] Kleurstalen van huid, haar, iris en kleding binnen ΔE < 8 van §2.13.

**Visueel (door jou):**
- [ ] Front- en ¾-head naast het hero-portret: *"dit is dezelfde Mahir / dezelfde Malik"*.
- [ ] Gezicht volledig neutraal, mond dicht, geen expressie.
- [ ] Mahirs haar is de hero-versie (golvend, plukken), **niet** krullend.
- [ ] Maliks krullen zijn rond, dicht en kastanjebruin.
- [ ] A-pose, voeten parallel, geen accessoires.
- [ ] Geen merken; één mouwbaan en één broekstreep bij Mahir.
- [ ] Views onderling consistent: hetzelfde haar, dezelfde kleding-details in elke hoek.

Na akkoord wordt turnaround v001 **vergrendeld**, net als de sheet. Wijzigingen daarna alleen als v002 met nieuwe goedkeuring.

---

## 6. Wat hierna komt (nog niet uitvoeren)

1. Jij keurt deze spec (maten, beslissingen, outfit-correcties).
2. ✅ Lege turnaround-templates met hulplijnen gegenereerd (`scripts/turnaround/generate_templates.py`).
3. De turnaround wordt gemaakt volgens route 1, 2 of 3 en gekeurd (G2).
4. Pas dan: Blender-referentiescene met image-planes op deze schaal, en de blockout.
