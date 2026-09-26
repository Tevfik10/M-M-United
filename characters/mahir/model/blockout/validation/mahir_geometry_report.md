# Geometrie-validatie blockout: mahir

- Resultaat: **FAIL** · PASS 64 · FAIL 4 · INFO 1
- Spec v1.2.0 · style v1.0.0 · builder v1.0.0 · standaardtolerantie 2.0 mm

| Status | Check | Gemeten | Spec | Δ mm | Tol mm | Omschrijving |
|---|---|---|---|---|---|---|
| FAIL | `elbow_L` | 0.6394 | 0.67138 | -31.98 | 2.0 | elleboog-hoogte t.o.v. template-constructie — Spec-conflict: de A-pose-constructie (v1.1.0) laat de armas door het acromion lopen; met armvolume zou de arm dan boven de gelockte schouderlijn uitsteken. Het gewricht ligt daarom een armstraal lager/binnen (zie docs/MAHIR_BLOCKOUT.md). |
| FAIL | `wrist_L` | 0.53425 | 0.5646 | -30.36 | 2.0 | pols-hoogte t.o.v. template-constructie — Spec-conflict: de A-pose-constructie (v1.1.0) laat de armas door het acromion lopen; met armvolume zou de arm dan boven de gelockte schouderlijn uitsteken. Het gewricht ligt daarom een armstraal lager/binnen (zie docs/MAHIR_BLOCKOUT.md). |
| FAIL | `elbow_R` | 0.6394 | 0.67138 | -31.98 | 2.0 | elleboog-hoogte t.o.v. template-constructie — Spec-conflict: de A-pose-constructie (v1.1.0) laat de armas door het acromion lopen; met armvolume zou de arm dan boven de gelockte schouderlijn uitsteken. Het gewricht ligt daarom een armstraal lager/binnen (zie docs/MAHIR_BLOCKOUT.md). |
| FAIL | `wrist_R` | 0.53425 | 0.5646 | -30.36 | 2.0 | pols-hoogte t.o.v. template-constructie — Spec-conflict: de A-pose-constructie (v1.1.0) laat de armas door het acromion lopen; met armvolume zou de arm dan boven de gelockte schouderlijn uitsteken. Het gewricht ligt daarom een armstraal lager/binnen (zie docs/MAHIR_BLOCKOUT.md). |
| INFO | `torso_top_neck_base` | 0.80548 |  |  |  | hoogste punt romp (nekbasis/trapezius) — stijlkeuze: iets boven de schouderlijn, niet in de spec |
| PASS | `floor` | 0.0 | 0.0 | 0.0 | 2.0 | laagste punt model (schoenzolen) op Z=0 |
| PASS | `total_height_hair_top` | 1.175 | 1.175 | -0.0 | 2.0 | hoogste punt model = haartop |
| PASS | `hair_top` | 1.175 | 1.175 | -0.0 | 2.0 | hoogste punt haar |
| PASS | `skull_top` | 1.118 | 1.118 | 0.0 | 2.0 | hoogste punt schedel (zonder haar) |
| PASS | `chin` | 0.858 | 0.858 | -0.0 | 2.0 | laagste punt hoofd = kin |
| PASS | `head_height_H` | 0.26 | 0.26 | 0.0 | 2.0 | hoofdhoogte H = schedeltop - kin |
| PASS | `height_to_skull_top` | 1.118 | 1.118 | 0.0 | 2.0 | lengte tot schedeltop |
| PASS | `head_width` | 0.226 | 0.226 | -0.0 | 2.0 | hoofdbreedte zonder oren |
| PASS | `head_width_with_ears` | 0.299 | 0.299 | 0.0 | 2.0 | hoofdbreedte met oren |
| PASS | `head_depth` | 0.265 | 0.265 | -0.0 | 2.0 | diepte neuspunt -> achterhoofd |
| PASS | `ear_height_L` | 0.078 | 0.078 | -0.0 | 2.0 | oorhoogte (78 mm gelockt) |
| PASS | `ear_bottom_L` | 0.91 | 0.91 | 0.0 | 2.0 | onderkant oor |
| PASS | `ear_top_L` | 0.988 | 0.988 | -0.0 | 2.0 | bovenkant oor |
| PASS | `ear_protrusion_L` | 0.0365 | 0.036 | 0.5 | 2.0 | oor steekt uit t.o.v. schedelzijde |
| PASS | `eye_line_L` | 0.954 | 0.954 | -0.0 | 2.0 | midden oog = ooglijn |
| PASS | `eye_width_L` | 0.06 | 0.06 | 0.0 | 2.0 | oogbreedte E |
| PASS | `eye_opening_L` | 0.0468 | 0.0468 | 0.0 | 2.0 | ooghoogte (opening) |
| PASS | `ear_height_R` | 0.078 | 0.078 | -0.0 | 2.0 | oorhoogte (78 mm gelockt) |
| PASS | `ear_bottom_R` | 0.91 | 0.91 | 0.0 | 2.0 | onderkant oor |
| PASS | `ear_top_R` | 0.988 | 0.988 | -0.0 | 2.0 | bovenkant oor |
| PASS | `ear_protrusion_R` | 0.0365 | 0.036 | 0.5 | 2.0 | oor steekt uit t.o.v. schedelzijde |
| PASS | `eye_line_R` | 0.954 | 0.954 | -0.0 | 2.0 | midden oog = ooglijn |
| PASS | `eye_width_R` | 0.06 | 0.06 | 0.0 | 2.0 | oogbreedte E |
| PASS | `eye_opening_R` | 0.0468 | 0.0468 | 0.0 | 2.0 | ooghoogte (opening) |
| PASS | `eye_gap` | 0.06 | 0.06 | -0.0 | 2.0 | afstand tussen de ogen (binnenhoeken) |
| PASS | `nose_tip` | 0.91 | 0.91 | 0.0 | 2.0 | hoogte neuspunt (meest voorwaartse punt) |
| PASS | `nose_width` | 0.039 | 0.039 | -0.0 | 2.0 | neusbreedte |
| PASS | `mouth_line` | 0.889 | 0.889 | -0.0 | 2.0 | midden mondlijn |
| PASS | `mouth_width` | 0.09 | 0.09 | 0.0 | 2.0 | mondbreedte in rust |
| PASS | `hair_width` | 0.312 | 0.312 | 0.0 | 2.0 | breedste punt haar |
| PASS | `hair_volume_top` | 0.057 | 0.0572 | -0.2 | 2.0 | haarvolume boven de schedel |
| PASS | `hair_volume_back` | 0.026 | 0.026 | 0.0 | 3.0 | haarvolume achter |
| PASS | `hair_volume_temples` | 0.03103 | 0.0312 | -0.17 | 3.0 | haarvolume slapen (haarkap, zonder plukken) |
| PASS | `forelock_lowest_tip` | 1.0364 | 1.0364 | -0.0 | 2.0 | laagste voorlok = wenkbrauw + 0.10 H |
| PASS | `ears_free_of_hair` | 0 | 0 |  |  | aantal haar-vertices binnen het volume van de oren |
| PASS | `shoulder_line` | 0.793 | 0.793 | -0.0 | 2.0 | schouderlijn = bovenkant schouders (acromion) |
| PASS | `shoulder_width` | 0.26 | 0.26 | -0.0 | 2.0 | schouderbreedte acromion-acromion (romp + deltoïden, zonder armen) |
| PASS | `neck_length` | 0.065 | 0.065 | -0.0 | 2.0 | kin -> schouderlijn |
| PASS | `crotch` | 0.377 | 0.377 | 0.0 | 2.0 | laagste punt romp = kruis |
| PASS | `hips_width` | 0.221 | 0.221 | 0.0 | 2.0 | heupbreedte |
| PASS | `waist_width` | 0.2028 | 0.2028 | 0.0 | 3.0 | taillebreedte (smalste punt) |
| PASS | `upper_arm_L` | 0.172 | 0.172 | 0.0 | 2.0 | bovenarm gewricht -> elleboog |
| PASS | `forearm_L` | 0.151 | 0.151 | -0.0 | 2.0 | onderarm elleboog -> pols |
| PASS | `arm_angle_L` | 45.0 | 45.0 |  |  | bovenarm, graden onder de horizontaal — eenheid: graden |
| PASS | `hand_length_L` | 0.094 | 0.094 | 0.0 | 2.0 | hand: pols -> middelvingertop |
| PASS | `palm_width_L` | 0.047 | 0.047 | 0.0 | 2.0 | handpalmbreedte (palm-object, zonder duim) |
| PASS | `upper_arm_R` | 0.172 | 0.172 | 0.0 | 2.0 | bovenarm gewricht -> elleboog |
| PASS | `forearm_R` | 0.151 | 0.151 | -0.0 | 2.0 | onderarm elleboog -> pols |
| PASS | `arm_angle_R` | 45.0 | 45.0 |  |  | bovenarm, graden onder de horizontaal — eenheid: graden |
| PASS | `hand_length_R` | 0.094 | 0.094 | 0.0 | 2.0 | hand: pols -> middelvingertop |
| PASS | `palm_width_R` | 0.047 | 0.047 | 0.0 | 2.0 | handpalmbreedte (palm-object, zonder duim) |
| PASS | `knee_L` | 0.187 | 0.187 | 0.0 | 2.0 | midden kniegewricht |
| PASS | `ankle_L` | 0.065 | 0.065 | -0.0 | 2.0 | midden enkelgewricht (65 mm) |
| PASS | `shoe_length_L` | 0.195 | 0.195 | 0.0 | 2.0 | schoenlengte |
| PASS | `shoe_width_L` | 0.078 | 0.078 | 0.0 | 2.0 | schoenbreedte |
| PASS | `shoe_height_L` | 0.091 | 0.091 | -0.0 | 2.0 | schoenhoogte incl. kraag |
| PASS | `sole_thickness_L` | 0.021 | 0.021 | -0.0 | 2.0 | zooldikte |
| PASS | `knee_R` | 0.187 | 0.187 | 0.0 | 2.0 | midden kniegewricht |
| PASS | `ankle_R` | 0.065 | 0.065 | -0.0 | 2.0 | midden enkelgewricht (65 mm) |
| PASS | `shoe_length_R` | 0.195 | 0.195 | 0.0 | 2.0 | schoenlengte |
| PASS | `shoe_width_R` | 0.078 | 0.078 | 0.0 | 2.0 | schoenbreedte |
| PASS | `shoe_height_R` | 0.091 | 0.091 | -0.0 | 2.0 | schoenhoogte incl. kraag |
| PASS | `sole_thickness_R` | 0.021 | 0.021 | -0.0 | 2.0 | zooldikte |
| PASS | `symmetry_L_R` | 0.0 | 0.0 | 0.0 | 0.5 | grootste verschil bounding box links vs gespiegeld rechts |
