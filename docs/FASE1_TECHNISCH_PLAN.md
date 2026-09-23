# Fase 1 — Technisch plan: Mahir & Malik als master 3D-characters

> Status: **concept, ter beoordeling**. Er is nog geen productiecode gebouwd.
> Kernregel: **character consistency gaat boven snelheid en automatisering.**

---

## 0. Openstaand blokkerend punt: de character sheet

De character sheet zat **niet** bij de opdracht (geen afbeelding ontvangen, repo was leeg).
Daarom kan ik stap 1 en 2 (visuele analyse) nog niet op de echte afbeelding uitvoeren. Ik ga
hieronder niets verzinnen over gezichten of kleding. Wat er nu wél staat:

- de kenmerken die jij expliciet hebt genoemd (rood/donker haar voor Mahir, geel/krullend bruin haar voor Malik);
- een **analyse-checklist** (§1) die ik invul zodra de sheet er is;
- de rest van het plan (§3–§9). Dat hangt niet af van de exacte pixels.

**Actie voor jou:** zet de sheet in `characters/_reference/mm_character_sheet_v001.png`
(of upload hem in de chat). Daarna vul ik §1–§2 in met concrete metingen.

---

## 1. Analyse van de character sheet (in te vullen)

Per personage leggen we elk kenmerk vast als **meetbare specificatie**, niet als losse indruk.
Dit wordt later `characters/<naam>/spec/identity_spec.yaml`, en de validatiescripts lezen dat bestand.

| Categorie | Wat we vastleggen | Mahir | Malik |
|---|---|---|---|
| Aanwezige views | front / ¾ / side / back / expressies / outfits? | ? | ? |
| Leeftijdsuitstraling | geschatte leeftijd, "kind/tiener" | ? | ? |
| Hoofd:lichaam-verhouding | aantal hoofdhoogtes (bijv. 4,5 kop) | ? | ? |
| Gezichtsvorm | rond/ovaal/hoekig, kinbreedte, wangvolume | ? | ? |
| Ogen | grootte t.o.v. gezicht, afstand, vorm, irisgrootte, iriskleur, oogleden, wimpers | ? | ? |
| Wenkbrauwen | dikte, vorm, kleur, hoogte boven oog | ? | ? |
| Neus | lengte, breedte, vorm van de punt | ? | ? |
| Mond | breedte t.o.v. oogafstand, lipvolume, standaard mondhoek | ? | ? |
| Oren | grootte, hoogte (t.o.v. ogen/neus), uitsteken | ? | ? |
| Haar | silhouet, aantal hoofdlokken, richting, scheiding, volume, kleur (hex) | donker, ? | bruin, krullend, ? |
| Huidskleur | hex-waarde licht/schaduw | ? | ? |
| Lichaamsbouw | schouderbreedte, armlengte, handgrootte, beenlengte | ? | ? |
| Standaardoutfit | kledingstukken, snit, logo's/nummers, schoenen | rood, ? | geel, ? |
| Kleurpalet | primaire/secundaire/accent (hex) | rood primair | geel primair |
| Signatuurkenmerken | wat hem direct herkenbaar maakt (top 3) | ? | ? |

**Verschil Mahir/Malik:** we noteren expliciet de kenmerken waarmee je ze in silhouet uit elkaar houdt
(haarsilhouet, lengte, bouw, kleur). Die moeten in elke shot overeind blijven.

## 2. Te behouden kenmerken (identity contract)

Zodra §1 is ingevuld, splitsen we elk kenmerk in drie niveaus:

- **LOCKED (nooit wijzigen):** hoofdmesh, gezichtsproporties, ogen, neus, oren, haarmesh/-silhouet,
  huidskleur, lichaamsproporties, rig-skelet, namen van shape keys.
- **CONTROLLED (alleen via goedgekeurde varianten):** outfits, schoenen, accessoires, vuil/zweet-overlays.
- **FREE (per scène):** pose, animatie, expressie via de rig, belichting, camera.

Wat al vastligt uit jouw opdracht:

- **Mahir:** donker kapsel met een vaste vorm, **rood** als primaire kleur, standaardoutfit afgeleid van de rode outfit.
- **Malik:** karakteristiek **krullend bruin** haar, **geel** als primaire kleur, standaardoutfit afgeleid van de gele outfit.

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
    `smile`, `smile_L/R`, `frown`, `jaw_open`, `mouth_surprised`, `cheek_puff`, `sneer_L/R`;
  - visemes (Preston Blair/Rhubarb-set): `vis_A` (MBP), `vis_B` (K/S/T…), `vis_C` (E), `vis_D` (AI), `vis_E` (O), `vis_F` (U/W), `vis_G` (F/V), `vis_H` (L), `vis_X` (rust).
- **Control bones** in een face-rig-UI: een oog-target (look left/right), jaw-bone, oogleden en wenkbrauwen. Drivers koppelen die aan de shape keys.
- **Expressie-presets** (smile, angry, surprised, sad) als pose-assets. Scripts en de latere scene-JSON roepen die op met één naam.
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

1. Jij levert de character sheet aan. Ik vul §1–§2 in met concrete metingen en kleuren.
2. We beslissen: **3D-artist voor hoofd en haar**, of iteratief zelf in Blender.
3. Samen maken en keuren we de turnaround (G2).
4. Pas daarna: repo-skelet, `.gitattributes`/LFS, vastgepinde Blender-versie en de eerste bpy-scripts
   (referentiescene, validatie-skelet, Rigify-generatie).

**Hier stop ik, zoals gevraagd:** geen pilot, geen frontend, geen episode-generator.
