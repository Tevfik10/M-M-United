# Fase 1 — Technisch plan: Mahir & Malik als master 3D-characters

> Status: **concept, ter beoordeling**. Er is nog geen productiecode gebouwd.
> Kernregel: **character consistency gaat boven snelheid en automatisering.**

---

## 0. Bron: de character sheet

- Bestand: `characters/_reference/mm_character_sheet_v001.png` (1536×1024 px, sha256 `9d65d868…9c303`)
- Dit is de **visuele source of truth**. Het bestand wordt nooit bewerkt of overschreven.
- De kleurwaarden hieronder zijn met een script uit de pixels gemeten. Ik heb de **turnaround-views** gebruikt,
  omdat die in neutraal studiolicht staan; de hero-afbeelding heeft warm zonsonderganglicht.
  Het zijn *gerenderde* kleuren, geen albedo. De uiteindelijke materiaalwaarden stellen we af in look-dev,
  totdat een render in hetzelfde neutrale licht deze waarden benadert.

### Wat de sheet bevat, en of dat genoeg is voor 3D

| Onderdeel | Aanwezig | Bruikbaar voor 3D? |
|---|---|---|
| Hero-shot (¾ view, zittend) | ja | ✅ beste bron voor gezicht en haar (hoogste resolutie) |
| Close-up portret per character | ja | ✅ gezicht, ¾ view |
| Turnaround voor / zij / achter / zij | ja | ⚠️ goed voor silhouet en outfit, maar **klein (±200 px hoog)**, in perspectief, ontspannen pose |
| 6 expressies per character | ja | ✅ directe referentie voor de shape keys |
| 3 extra outfits (school/sport/vakantie) | ja | ✅ voor later |
| Accessoires, huisdier (Misket), familie (Baba, Anne), locaties | ja | buiten scope van Fase 1 |

**Conclusie:** qua *identiteit* voldoende, qua *modelleer-referentie* te klein.
Vóór het modelleren hebben we een **turnaround in hoge resolutie** nodig: orthografisch, A-pose,
minimaal 2048 px hoog per view, met front, side, back en ¾. Dit is gate G2.

### Inconsistenties in de sheet zelf

De sheet is duidelijk AI-gegenereerd. Daardoor verschillen de views onderling. In 3D bestaat er maar
**één** versie, dus we moeten per punt kiezen. Mijn voorstel staat hieronder; jij beslist.

| # | Inconsistentie | Voorstel canoniek |
|---|---|---|
| 1 | Mahirs haar is in de **turnaround** duidelijk krullerig (bijna als Malik), in hero, portret en expressies **warrig-golvend met plukken** | Hero + expressies zijn leidend. Zo blijft het silhouet duidelijk anders dan bij Malik |
| 2 | Mahirs rugzak: **zwart** (achterview), **navy** (zijviews), **rood met maansikkel** (accessoires) | Default: zwart met rode accenten. De rode Turkije-rugzak wordt een accessoire |
| 3 | Mahirs broek: in de zijview met **witte zijstrepen**, elders zonder | Donkere cargo-jogger zonder strepen. Beslissen |
| 4 | **Lengteverschil:** in de turnaround zijn beide jongens ongeveer even groot (elk paneel apart geschaald); in de hero is Malik duidelijk kleiner | Malik ≈ **0,87×** Mahirs lengte (4 vs 6 jaar); zie §1 |
| 5 | Details van de Turkse vlag, ritsen en koordjes verschillen per view | Eén versie vastleggen in de hi-res turnaround |
| 6 | De sportoutfits hebben een **swoosh-achtig merklogo**; Maliks geel-navy #10-tenue lijkt op bestaande clubtenues | Eigen logo en eigen tenue-ontwerp. **Geen merken of clubs** |
| 7 | De stijl ligt heel dicht bij één bekende grote animatiestudio | Eigen identiteit via materialen, licht en shape language (zie §2.4). Het gezicht blijft identiek aan de sheet |

---

## 1. Analyse van de character sheet

### 1.1 Mahir: oudere broer, 6 jaar

**Persoonlijkheid (uit de sheet):** stoer, fanatiek, competitief, zorgzaam, echte leider.
Hobby's: voetbal, gamen, nieuwe dingen ontdekken. Droom: profvoetballer worden.
Typische uitspraak: *"Ben ik de beste? Tuurlijk!"* De vaste lichaamstaal volgt daaruit:
zelfverzekerd, borst vooruit, handen in de zij.

| Kenmerk | Beschrijving |
|---|---|
| **Proportie** | ±3,6 koppen hoog (incl. haarvolume); groot hoofd, slank lichaam, lange benen t.o.v. Malik |
| **Gezichtsvorm** | Zacht ovaal, iets **langer en smaller dan Malik**; afgeronde kin met een lichte kaaklijn; volle wangen, maar minder babyrond |
| **Ogen** | Groot en rond, met een grote **warmbruine iris** (±60% van de oogopening) en een grote pupil; twee catchlights; bovenooglid iets zwaarder (licht halfgesloten = zelfverzekerd) |
| **Wenkbrauwen** | **Dik, donker, vrij recht**, licht naar binnen/omlaag gekanteld. Zijn sterkste expressiemiddel (boos, zelfvertrouwen) |
| **Neus** | Klein, rond, "knopneus", licht opgewipt |
| **Mond** | Middelbreed; standaard een **scheve zelfverzekerde grijns** (smirk, rechtermondhoek hoger); dunne lippen |
| **Oren** | **Groot en duidelijk uitstekend**, op ooghoogte; een herkenbaar kenmerk |
| **Haar** | **Zeer donkerbruin** (geen zwart). Warrig, golvend en veel volume bovenop; losse plukken wijzen omhoog en opzij; een paar lokken vallen op het voorhoofd; zijkanten korter, oren vrij |
| **Huid** | Warm licht-olijf met **rode blosjes** op de wangen; mogelijk subtiele sproetjes (zie open vraag) |
| **Standaardoutfit** | Rood trainingsjack met witte strepen over de mouwen, **witte capuchon/hoodie-kraag**, witte koordjes, rits, **Turkse maan en ster** (wit) op de linkerborst, grijze manchetten · donkere (zwartbruine) cargo-jogger met zakken op de dijen, elastische enkels · witte sneakers met rood en zwart · zwarte rugzak |
| **Silhouet-signatuur** | ① warrig puntig haar met plukken ② grote uitstekende oren ③ rood jack met witte strepen |

**Gemeten kleuren (turnaround, neutraal licht):**

| Onderdeel | Schaduw | Mid | Licht |
|---|---|---|---|
| Haar | `#190B07` | `#3E1F14` | `#76462D` |
| Huid | `#C76435` | `#F29155` | `#E5B790` |
| Jack rood | `#990B0D` | `#D42218` | – |
| Broek | `#1C0E0B` | `#3D241D` | – |

**Expressies op de sheet:** blij · zelfvertrouwen · verrast · boos · gedachten · lachen.

### 1.2 Malik: jongere broer, 4 jaar

**Persoonlijkheid (uit de sheet):** vrolijk, slim, ondeugend, grappig, creatief.
Hobby's: voetbal, lego, katten, verkennen. Droom: de wereld rondreizen.
Typische uitspraak: *"Kom op, dit wordt leuk!"* De vaste lichaamstaal: open, stuiterend, nieuwsgierig.

| Kenmerk | Beschrijving |
|---|---|
| **Proportie** | ±3,1 koppen hoog; nog groter hoofd t.o.v. het lichaam; kortere ledematen; iets molliger |
| **Gezichtsvorm** | **Rond**, bolle wangen, zachte kleine kin; echt peutergezicht |
| **Ogen** | **Nog groter en ronder dan bij Mahir**, met een grote bruine iris; wijd open, oprecht en nieuwsgierig |
| **Wenkbrauwen** | **Lichter bruin** (haarkleur), **dunner en geboogd**, hoog boven het oog |
| **Neus** | Klein, rond knopneusje, iets breder en platter dan bij Mahir |
| **Mond** | Standaard een **brede open lach met zichtbare boventanden**; ondeugende scheve variant bij "ondeugend" |
| **Oren** | Middelgroot, deels onder de krullen, wel zichtbaar |
| **Haar** | **Kastanje/roodbruin**, **veel dichte krullen** (ringlets) in een ronde bol; volume rondom, ook in de nek; krullen vallen tot op het voorhoofd |
| **Huid** | Vrijwel dezelfde tint als Mahir (broers), een fractie lichter en rozer; rode blosjes |
| **Standaardoutfit** | **Gele hoodie** met capuchon, koordjes, kangoeroezak en een grote **zwart-witte voetbal** op de borst · donkere cargo-jogger · witte sneakers met **blauw/navy** · **blauwe rugzak met voetbal** |
| **Silhouet-signatuur** | ① ronde bol kastanjekrullen ② kleiner en ronder lijf ③ gele hoodie met voetbal |

**Gemeten kleuren (turnaround, neutraal licht):**

| Onderdeel | Schaduw | Mid | Licht |
|---|---|---|---|
| Haar | `#331105` | `#672B10` | `#9B4A20` |
| Huid | `#CF6E3E` | `#F19359` | `#EFBB8F` |
| Hoodie geel | `#E18D0B` | `#FABD21` | – |
| Broek | `#271A17` | `#5C321E` | – |

**Expressies op de sheet:** blij · verrast · ondeugend · nieuwsgierig · bedenkelijk · lachen.

### 1.3 Hoe houd je ze uit elkaar (ook op 20 meter afstand)

| | Mahir | Malik |
|---|---|---|
| Lengte | 1,00× (voorstel: ±1,15 m) | **±0,87×** (±1,00 m) |
| Haarsilhouet | puntig, warrig, plukken omhoog | rond, dichte krullen |
| Haarkleur | bijna zwart-bruin | kastanje/roodbruin |
| Kleur | **rood** | **geel** |
| Houding | zelfverzekerd, borst vooruit | open, stuiterend |
| Gezicht | ovaal, dikke rechte wenkbrauwen, smirk | rond, dunne geboogde wenkbrauwen, brede lach |

**Test:** beide characters als zwart silhouet renderen. Ze moeten dan direct uit elkaar te houden zijn.
Dit wordt een automatische check (§8).

### 1.4 Beslissingen (2026-09-24)

| Vraag | Besluit |
|---|---|
| Mahirs haar | hero-versie: warrig/golvend met plukken omhoog, geen krullen |
| Sproetjes Mahir | nee |
| Lengteverhouding | Malik = 0,87× Mahir |
| Mahirs rugzak | rood met Turkse vlag (accessoire) |
| Mahirs broek | met witte zijstreep (één streep) |
| Iriskleur | Mahir warmbruin, Malik amber (iets lichter) |
| Merken | geen bestaande merken of merkachtige logo's; eigen kleding |
| Werkwijze | zelf stap voor stap in Blender, nog geen externe 3D-artist |

Maatvoering en turnaround-eisen: [`MODELING_TURNAROUND_SPEC.md`](MODELING_TURNAROUND_SPEC.md).

---

## 2. Te behouden kenmerken (identity contract)

Elk kenmerk valt in één van drie niveaus. Machineleesbaar staat dit in
`characters/<naam>/spec/identity_spec.yaml`.

### 2.1 LOCKED: nooit wijzigen, in geen enkele aflevering

- Hoofd-mesh: gezichtsvorm, ogen (vorm, grootte, positie), neus, oren, mond in rust
- Haar-mesh en haarkleur: Mahirs warrige plukken, Maliks krullenbol
- Iriskleur, huidskleur, blosjes
- Wenkbrauwvorm in rust (Mahir dik en recht, Malik dun en geboogd)
- Lichaamsproporties en lengteverhouding
- Rig-skelet, bone-namen, shape-key-namen
- Kleurtoewijzing: **Mahir = rood, Malik = geel**. Elke outfit bevat de eigen primaire kleur als accent

### 2.2 CONTROLLED: alleen via goedgekeurde varianten

- Outfits: default, school, sport, vakantie. Later meer, maar altijd op dezelfde body
- Rugzakken, petten en accessoires
- Vuil, zweet, nat haar en andere overlays

### 2.3 FREE: per scène

- Pose, animatie, expressie (via de rig), camera, belichting, DoF

### 2.4 Eigen visuele identiteit (serie-look)

De gezichten blijven exact zoals op de sheet. De series-look maken we eigen via:
- een kenmerkend "zonsondergang-Istanbul"-kleurgrading (warm goud + turquoise schaduwen);
- zachte, licht handgeschilderde textures (stoffen met zichtbare weefstructuur), geen plastic look;
- eigen grafische elementen: het M&M United-logo, een eigen tenue-ontwerp en eigen sneakers zonder merken.

---

## 3. Welke gratis/open-source workflow past het best?

### Opties die ik heb vergeleken

| Aanpak | Tools | Kwaliteit topologie | Gelijkenis met sheet | Rig-/lipsyncgeschikt | Oordeel |
|---|---|---|---|---|---|
| **A. AI image-to-3D** | TRELLIS (MIT), TripoSR (MIT), InstantMesh (Apache-2.0), Hunyuan3D-2 | Slecht: triangle soup, geen edge loops rond ogen en mond, belichting in de texture gebakken | Redelijk qua volume, zwak in gezichtsdetail | **Nee**, niet direct | Alleen geschikt als **blockout-referentie** |
| **B. Handmatig modelleren in Blender** met de sheet als orthografische referentie | Blender | Uitstekend (zelf bepaald) | Het hoogst, mits een goede modeller | **Ja** | Kwalitatief de beste route, maar arbeidsintensief |
| **C. Hybride (aanbevolen)** | AI-blockout → sculpt & retopo in Blender → Rigify + shape keys | Uitstekend na retopo | Het hoogst | **Ja** | **Aanbevolen** |
| D. Generieke base mesh (MakeHuman/MPFB2) | MPFB2 (GPL) | Goed | Laag: realistische proporties, geen stylized kinderlook | Ja | Hooguit als lichaamsbasis. Voor de hoofden ongeschikt |
| E. Mixamo/VRoid e.d. | gratis maar niet open-source | wisselend | laag / anime-look | deels | Afgeraden als bron van het character |

**Licentie-waarschuwing:** de community-licentie van Hunyuan3D-2 **sluit de EU uit** (en ook het VK en Zuid-Korea).
Vanuit Nederland gebruiken we het dus niet. TRELLIS (MIT) is de veilige keuze voor de blockout.

### Aanbevolen workflow (C, hybride)

1. **Turnaround vastleggen.** Een goede 3D-conversie heeft minimaal *front + side* nodig, liefst ook *back* en *¾*.
   Heeft de sheet die niet, dan maken we ze eerst, als 2D-stap die je keurt vóór er 3D-werk gebeurt.
   Dat kan getekend (Krita, gratis) of met AI-hulp, maar het resultaat moet jij goedkeuren, want hier ontstaat de meeste drift.
2. **Blockout.** Optioneel TRELLIS op de front-view, alleen om snel volume en proporties te checken.
3. **Sculpt en modelleer in Blender**, met de sheet als image-planes in orthografische views.
4. **Retopologie** naar schone quad-topologie, met edge loops rond ogen, mond en gewrichten.
5. Daarna materialen, haar, rig, facial rig en animaties (zie §5).

---

## 4. Is Blender-only realistisch?

**Grotendeels ja.** De kern (modelleren, sculpten, retopo, UV, materialen, haar, Rigify, shape keys,
animatie, NLA, renderen met EEVEE of Cycles) kan volledig in Blender. Nodig zijn wel deze gratis aanvullingen:

| Tool | Licentie | Waarvoor | Nodig? |
|---|---|---|---|
| **Blender 4.x LTS** (vastgepind op één versie) | GPL | alles | verplicht |
| **FFmpeg** | LGPL/GPL | audio/video-muxing, montage, encoding | verplicht |
| **Rhubarb Lip Sync** | MIT | automatische mondvormen uit audio; de `phonetic`-recognizer werkt taalonafhankelijk, dus ook voor Turks | sterk aanbevolen |
| **Git + Git LFS** | MIT | versiebeheer van `.blend`-bestanden en textures | verplicht |
| **Krita** | GPL | turnaround-tekeningen, handgeschilderde textures | aanbevolen |
| **TRELLIS** | MIT | blockout uit afbeelding (heeft een NVIDIA-GPU met ±16 GB VRAM nodig) | optioneel |
| **FreeMoCap** | AGPL | mocap uit video voor ren- en duikbewegingen | optioneel, later |

**Eerlijke inschatting:** de *software* is Blender-only realistisch. De *vaardigheid* is het echte knelpunt.
Een gezicht zo sculpten dat het "exact dezelfde Mahir" is, en expressie-shape keys die charmant blijven,
is ambachtswerk. Reken op één van deze twee:

- **(a)** een (freelance) 3D-character-artist voor sculpt, retopo en facial shapes, ongeveer 1–3 weken per character; of
- **(b)** veel iteratierondes waarin ik bpy-scripts, renders en correcties aanlever en jij in Blender bijstuurt.

Voor de kwaliteit die je beschrijft ("animated movie look") adviseer ik **(a) voor het hoofd en haar**.
Al het andere kan (b) zijn.

---

## 5. Stappenplan: character sheet → animation-ready character

Elke stap eindigt met een **goedkeuringsgate** (G). Zonder jouw akkoord gaan we niet verder.

| # | Stap | Hoe | Output | Gate |
|---|---|---|---|---|
| 1 | Sheet analyseren | §1 invullen, kleuren samplen (hex), verhoudingen meten | `identity_spec.yaml` | G1: spec klopt |
| 2 | Turnaround | front/side/back/¾ uit de sheet, zelfde lijnvoering | `reference/turnaround_*.png` | **G2: dit is Mahir/Malik** |
| 3 | Referentiescene | bpy-script zet image-planes, schaal (meters) en camera's klaar | `*_modeling_ref.blend` | – |
| 4 | Blockout | primitives of TRELLIS; proporties vergelijken via overlay-renders | `*_blockout.blend` | G3: silhouet en proporties |
| 5 | Sculpt hoofd | multires-sculpt; ogen, neus, oren en mond volgens de spec | `*_sculpt.blend` | **G4: gezicht = sheet** (front-/¾-/profielrender naast sheet) |
| 6 | Retopologie | quad-mesh; loops rond ogen en mond; ±15–25k quads per character; symmetrisch | `*_retopo.blend` | G5: topologiecheck (script) |
| 7 | Ogen | aparte bol-meshes (sclera, iris-texture, cornea met refractie/spec) | onderdeel van model | G6: blik en schittering |
| 8 | Haar | **gesculpte mesh-lokken** (stylized clumps), geen particle-haar | haar-mesh | **G7: haarsilhouet = sheet** |
| 9 | UV's en textures | UV-unwrap; huid met Principled BSDF + subsurface; handgeschilderde accenten (Krita / Blender texture paint); kleding met stof-normal-maps | textures in `textures/` | G8: turntable in look-dev-licht |
| 10 | Kleding | standaardoutfit als aparte mesh-objecten op hetzelfde body | outfit-collectie | G9 |
| 11 | Body-rig | **Rigify** (ingebouwd): metarig passen → rig genereren → automatic weights → handmatige cleanup van schouders, heupen, knieën en nek | rig | G10: deformatie-testposes |
| 12 | Facial rig | **shape keys + control bones met drivers** (zie hieronder) | face-controls | **G11: expressiesheet** |
| 13 | Validatie en lock | scripts controleren alles (§8); master wordt vergrendeld en getagd | `*_master.blend` v1.0.0 | **G12: MASTER APPROVED** |
| 14 | Basisanimaties | keyframes op het gedeelde skelet; optioneel mocap + retarget | action-library | G13 per animatie |

**Waarom mesh-haar en geen particle/curve-haar:**
- het silhouet is exact controleerbaar en blijft identiek in elke shot (cruciaal voor Maliks krullen);
- geen simulatieruis tussen frames;
- snel te renderen in EEVEE;
- deze look past bij stylized animatie.

Maliks krullen bouwen we als set gesculpte krul-clumps. Eventueel maken we ze met geometry nodes op curves en zetten
we ze daarna om naar mesh, zodat ze vastliggen. Secundaire beweging (wiebelen bij rennen) komt later via
een paar haar-bones, niet via simulatie.

**Facial rig, ontwerp:**
- **Shape keys**, voor ieder character met de hand gesculpt. Namen zijn identiek bij beide characters, zodat scripts ze op dezelfde manier aansturen:
  - expressies: `brow_up_L/R`, `brow_down_L/R`, `brow_angry`, `brow_sad`, `blink_L/R`, `eye_wide_L/R`, `eye_squint_L/R`,
    `smile`, `smile_L/R` (Mahirs smirk), `frown`, `jaw_open`, `mouth_surprised`, `cheek_puff`, `sneer_L/R`, `teeth_show`;
  - visemes (Preston Blair/Rhubarb-set): `vis_A` (MBP), `vis_B` (K/S/T…), `vis_C` (E), `vis_D` (AI), `vis_E` (O), `vis_F` (U/W), `vis_G` (F/V), `vis_H` (L), `vis_X` (rust).
- **Control bones** in een face-rig-UI: een oog-target (look left/right), jaw-bone, oogleden en wenkbrauwen. Drivers koppelen die aan de shape keys.
- **Expressie-presets** als pose-assets, precies de expressies van de sheet:
  Mahir `blij`, `zelfvertrouwen`, `verrast`, `boos`, `gedachten`, `lachen`;
  Malik `blij`, `verrast`, `ondeugend`, `nieuwsgierig`, `bedenkelijk`, `lachen`;
  plus `sad` voor allebei. Elke preset wordt naast het sheet-plaatje gerenderd en goedgekeurd (G11). Scripts en de latere scene-JSON roepen die op met één naam.
- **Lip sync:** audio → Rhubarb → tijdcodes → bpy zet keyframes op `vis_*` → blend met de actieve expressie.

**Basisanimaties** (idle, walk, run, talk, blink, look L/R, smile, surprised, angry, kick, goalkeeper dive, celebrate):
- Beide characters krijgen **exact dezelfde bone-namen en -hiërarchie**. Eén action-library werkt dan voor allebei;
  proporties corrigeren we per character met een kleine offset of tweak-layer.
- Loops (idle, walk, run) keyframen we met de hand of via bpy-procedureel. Actiemomenten (kick, dive, celebrate)
  keyframen we met de hand, eventueel met mocap-referentie.
- Blink, look en talk worden **procedurele lagen** (bpy), zodat ze op elke body-actie gestapeld kunnen worden via NLA.

---

## 6. Wat kan Claude betrouwbaar automatiseren, en wat niet?

**Belangrijk:** ik kan Blender headless draaien en de **gerenderde beelden bekijken**. Visuele controle
gaat dus via renders, niet via een live viewport. Esthetisch oordeel blijft bij jou.

| Onderdeel | Claude (bpy/scripts) | Mens nodig | Toelichting |
|---|---|---|---|
| Projectstructuur, naamconventies, Git LFS | ✅ volledig | – | |
| Referentie-setup (image-planes, camera's, schaal) | ✅ volledig | – | |
| Blockout uit primitives / TRELLIS draaien | ✅ grotendeels | check | |
| **Gezicht sculpten (gelijkenis)** | ⚠️ ruwe benadering | **✋ ja, essentieel** | het hart van de consistency; dit is kunst |
| **Haar sculpten (vooral Maliks krullen)** | ⚠️ procedurele basis | **✋ ja** | |
| Retopologie | ⚠️ hulp (checks, symmetrie) | **✋ ja** | automatische retopo geeft geen goede face loops |
| UV-unwrap | ✅ redelijk | cleanup | |
| Materialen / shader-setup | ✅ grotendeels | look-keuring | |
| Textures handschilderen | ❌ | ✋ | |
| Rigify-metarig plaatsen en rig genereren | ✅ grotendeels | check | bone-posities worden uit de mesh afgeleid |
| Weight painting | ⚠️ automatic weights | **✋ cleanup** | schouders, heupen en gezicht vragen handwerk |
| Shape keys **sculpten** | ⚠️ generieke basis | **✋ ja** | expressies moeten bij dit specifieke gezicht passen |
| Drivers, face controls, rig-UI | ✅ volledig | – | puur technisch |
| Validatie, hashes, manifests, testrenders | ✅ volledig | – | |
| Turntables en expressiesheets renderen | ✅ volledig | keuring | |
| Procedurele animaties (blink, look, talk-lagen, idle-ademhaling) | ✅ | check | |
| Walk/run-cycles | ⚠️ acceptabel | polish | |
| Kick, dive, celebrate (acting) | ⚠️ basis | **✋ polish** | overtuigende timing is ambacht |
| Lip sync (Rhubarb → keys) | ✅ volledig | check | |
| Linken, library overrides, renderen, FFmpeg | ✅ volledig | – | |

**Samengevat:** de *identiteit* (gezicht, haar, expressies, acting-polish) vraagt menselijk kunstwerk.
De *techniek eromheen* (setup, rig-mechaniek, validatie, assemblage, rendering) kan ik betrouwbaar automatiseren.

---

## 7. Projectstructuur (voorstel)

```
M-M-United/
├── README.md
├── .gitattributes              # Git LFS: *.blend *.png *.exr *.wav *.mp4 *.psd *.kra
├── pipeline.toml               # vastgepinde Blender-versie, paden, render-presets
├── docs/                       # plannen, conventies, stijlgids
├── characters/
│   ├── _reference/             # originele character sheet(s), read-only
│   ├── _shared/                # gedeelde skelet-definitie, face-rig-UI, shaders (eyes, skin)
│   ├── mahir/
│   │   ├── mahir_master.blend  # ★ MASTER
│   │   ├── manifest.json       # versie, hashes, bones, shape keys, goedkeuring
│   │   ├── spec/identity_spec.yaml
│   │   ├── reference/          # turnaround, kleurstalen
│   │   ├── textures/
│   │   ├── outfits/            # mahir_outfit_<naam>.blend (gelinkt, optioneel)
│   │   ├── golden/             # goedgekeurde referentierenders (turntable, expressies)
│   │   └── wip/                # sculpt/retopo-werkbestanden (nooit gelinkt in scènes)
│   └── malik/                  # identieke structuur
├── rigging/                    # bpy: rigify-generatie, drivers, face controls
├── animations/
│   ├── library/                # actions_body.blend, actions_face.blend (gedeeld skelet)
│   └── procedural/             # bpy: blink, look-at, talk-lagen
├── environments/               # istanbul_pitch/ ...
├── props/                      # football/, goal/ ...
├── cameras/                    # camera-rigs en presets (lenzen, DoF)
├── lighting/                   # light rigs, world/HDRI, look-dev-scène
├── audio/                      # dialogue/, sfx/, music/
├── lipsync/                    # Rhubarb-wrapper, viseme-mapping
├── scenes/                     # scene-JSON + gegenereerde .blend-shots
├── rendering/                  # renderpresets, batch-render
├── episodes/                   # per aflevering: script, shotlist, edit
├── scripts/
│   ├── validate/               # character-checks (zie §8)
│   └── tools/
└── tests/                      # headless Blender-tests voor de pipeline
```

---

## 8. Hoe dwingen we character consistency technisch af?

Consistency mag niet afhangen van discipline alleen. Daarom gebruiken we vijf lagen:

1. **Eén bron, altijd linken, nooit kopiëren.**
   Scènes gebruiken `bpy.data.libraries.load(..., link=True)` plus **Library Overrides**. Alleen pose, actions
   en een beperkte set properties (outfit-switch, expressie) zijn overridebaar. Mesh, haar, huid-, oog- en
   haarmateriaal en shape-key-data blijven gelinkt en zijn daardoor **in scènes niet bewerkbaar**.
   Een lokale (appended) kopie van een character in een scène laat de validatie falen.

2. **Identiteits-hash in het manifest.**
   `manifest.json` bevat per locked onderdeel een hash:
   - vertex-positions en topologie van body, head, hair en eyes;
   - shape-key-deltas;
   - bone-namen, rest-pose-matrices;
   - de materiaalparameters van huid, haar en ogen.

   `scripts/validate/check_character.py` rekent die hashes na. Afwijking zonder versiebump en goedkeuring = fout.

3. **Golden renders en visuele regressie.**
   Per character zijn er vaste "ID-shots": front, ¾, profiel, back, plus de expressiesheet (neutraal, smile,
   angry, surprised, sad, visemes). Elke wijziging aan een master rendert die opnieuw en vergelijkt ze met
   `golden/` (SSIM/pixel-diff met drempel). Jij keurt elk verschil.

   Daarnaast een **silhouettest**: beide characters worden als zwart silhouet gerenderd (front en ¾).
   Een eenvoudige vormvergelijking moet ze duidelijk uit elkaar houden (§1.3), en elk silhouet moet
   overeenkomen met zijn golden silhouet.

4. **Vaste contracten.**
   Bone-namen, shape-key-namen, collectienamen (`CH_mahir`, `CH_malik`) en objectnamen liggen vast in
   `characters/_shared/`. Scripts en de latere scene-JSON praten alleen via die namen, dus nooit direct tegen mesh-data.

5. **Versiebeheer en goedkeuring.**
   - Masters staan in Git LFS en krijgen semver-tags (`mahir-v1.0.0`).
   - Een wijziging aan een master gaat alleen via branch + review + golden-render-diff.
   - Scènes pinnen een masterversie.
   - Het manifest registreert wie wanneer goedkeurde.

**Outfits:** extra kleding-meshes op hetzelfde lichaam, als aparte gelinkte collectie of in een outfit-bestand.
Ze wijzigen het body/head/hair nooit. Hoogstens verbergen ze body-delen onder kleding via een mask-modifier.

**Render-consistentie:** vaste kleurbeheer-instellingen (AgX, vaste look), een vast look-dev-lichtrig voor keuring,
en een vastgepinde Blender-versie. Hetzelfde model kan er anders gaan uitzien bij een andere versie of kleurinstelling.

---

## 9. Master character files

| Bestand | Inhoud | Status |
|---|---|---|
| `characters/mahir/mahir_master.blend` | collectie `CH_mahir`: body, head, eyes, brows, lashes, teeth/tongue, **hair**, default rode outfit, Rigify-rig, face controls, shape keys, materialen, rig-UI | **LOCKED na G12** |
| `characters/malik/malik_master.blend` | idem, `CH_malik`, gele outfit, krullend haar | **LOCKED na G12** |
| `characters/<naam>/manifest.json` | versie, hashes, bone- en shape-key-lijst, goedkeuringslog | hoort bij de master |
| `characters/<naam>/golden/*` | goedgekeurde ID-shots en expressiesheet | hoort bij de master |
| `characters/_shared/skeleton_contract.json` | bone-hiërarchie en -namen die beide characters delen | locked |
| `characters/_shared/face_contract.json` | shape-key- en face-control-namen | locked |
| `animations/library/actions_body.blend`, `actions_face.blend` | herbruikbare actions op het gedeelde skelet | groeit per animatie |

Alles in `wip/` blijft werkmateriaal en wordt nooit door scènes gelinkt.

---

## 10. Voorstel volgende stap (na jouw akkoord)

1. ✅ Character sheet ontvangen; §0–§2 ingevuld; beslissingen in §1.4 genomen.
2. ✅ Besloten: iteratief zelf in Blender. Modeling-spec: `docs/MODELING_TURNAROUND_SPEC.md`.
3. Samen maken en keuren we de turnaround (G2).
4. Pas daarna: repo-skelet, `.gitattributes`/LFS, vastgepinde Blender-versie en de eerste bpy-scripts
   (referentiescene, validatie-skelet, Rigify-generatie).

**Hier stop ik, zoals gevraagd:** geen pilot, geen frontend, geen episode-generator.
