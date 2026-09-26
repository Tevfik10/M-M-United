# Geometrie-validatie blockout: mahir

- Resultaat: **PASS** · PASS 86 · WARNING 0 · FAIL 0 · INFO 3
- Spec v1.5.0 · style v3.5.0 · builder v3.5.0 · standaardtolerantie 2.0 mm

| Status | Check | Gemeten | Spec | Δ mm | Tol mm | Omschrijving |
|---|---|---|---|---|---|---|
| INFO | `eyeball_height_L` | 0.048 |  |  |  | oogbolhoogte (stijl, achter de oogleden) — de gelockte oogopening is de ZICHTBARE opening tussen de leden (spec v1.4.0) |
| INFO | `eyeball_height_R` | 0.048 |  |  |  | oogbolhoogte (stijl, achter de oogleden) — de gelockte oogopening is de ZICHTBARE opening tussen de leden (spec v1.4.0) |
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
| PASS | `ear_bottom_L` | 0.052 | 0.028-0.052 |  | 2.0 | onderkant oor boven de kin, binnen de (voorlopige) range — v1.5.0: oorpositie voorlopig, hoogte 78 mm definitief |
| PASS | `ear_top_L` | 0.13 | 0.106-0.13 |  | 2.0 | bovenkant oor boven de kin, binnen de (voorlopige) range — v1.5.0: oorpositie voorlopig, hoogte 78 mm definitief |
| PASS | `ear_protrusion_L` | 0.0365 | 0.036 | 0.5 | 2.0 | oor steekt uit t.o.v. schedelzijde |
| PASS | `eye_line_L` | 0.982 | 0.982 | -0.0 | 2.0 | midden oog = ooglijn |
| PASS | `eye_width_L` | 0.06 | 0.06 | 0.0 | 2.0 | oogbreedte E |
| PASS | `ear_height_R` | 0.078 | 0.078 | -0.0 | 2.0 | oorhoogte (78 mm gelockt) |
| PASS | `ear_bottom_R` | 0.052 | 0.028-0.052 |  | 2.0 | onderkant oor boven de kin, binnen de (voorlopige) range — v1.5.0: oorpositie voorlopig, hoogte 78 mm definitief |
| PASS | `ear_top_R` | 0.13 | 0.106-0.13 |  | 2.0 | bovenkant oor boven de kin, binnen de (voorlopige) range — v1.5.0: oorpositie voorlopig, hoogte 78 mm definitief |
| PASS | `ear_protrusion_R` | 0.0365 | 0.036 | 0.5 | 2.0 | oor steekt uit t.o.v. schedelzijde |
| PASS | `eye_line_R` | 0.982 | 0.982 | -0.0 | 2.0 | midden oog = ooglijn |
| PASS | `eye_width_R` | 0.06 | 0.06 | 0.0 | 2.0 | oogbreedte E |
| PASS | `eye_gap` | 0.06 | 0.06 | 0.0 | 2.0 | afstand tussen de ogen (binnenhoeken) |
| PASS | `upper_lid_rest_L` | 0.00174 | -0.05 iris .. +0.002 m | 1.74 |  | bovenlid t.o.v. iris-bovenkant (rustvorm: raakt, max 5% overlap, max 2 mm spleet) |
| PASS | `lower_lid_rest_L` | 0.00174 | 0.0-0.002 | 1.74 |  | onderlid 0-2 mm onder de iris |
| PASS | `eye_visible_opening_L` | 0.04428 | 0.0444 | -0.12 | 2.0 | zichtbare oogopening tussen de oogleden (spec v1.5.0: 0.74E) |
| PASS | `upper_lid_rest_R` | 0.00174 | -0.05 iris .. +0.002 m | 1.74 |  | bovenlid t.o.v. iris-bovenkant (rustvorm: raakt, max 5% overlap, max 2 mm spleet) |
| PASS | `lower_lid_rest_R` | 0.00174 | 0.0-0.002 | 1.74 |  | onderlid 0-2 mm onder de iris |
| PASS | `eye_visible_opening_R` | 0.04428 | 0.0444 | -0.12 | 2.0 | zichtbare oogopening tussen de oogleden (spec v1.5.0: 0.74E) |
| PASS | `brow_length_L` | 0.078 | 0.078 | -0.0 | 2.0 | lengte wenkbrauw |
| PASS | `brow_length_R` | 0.078 | 0.078 | -0.0 | 2.0 | lengte wenkbrauw |
| PASS | `brow_center_above_eye_L` | 0.04763 | 0.0474 | 0.23 | 3.0 | wenkbrauwmidden boven de ooglijn (0.79E; met 8 graden kanteling en boog, tol 3 mm) |
| PASS | `brow_center_above_eye_R` | 0.04763 | 0.0474 | 0.23 | 3.0 | wenkbrauwmidden boven de ooglijn (0.79E; met 8 graden kanteling en boog, tol 3 mm) |
| PASS | `lower_face_width_at_mouth` | 0.9802 | >= 0.93 |  |  | gezichtsbreedte op mondhoogte als fractie van fw |
| PASS | `widest_cheek_between_nose_and_eye` | 0.096 | 0.081-0.124 |  |  | midden van de breedste gezichtsband (boven de kin) tussen neus- en ooghoogte |
| PASS | `chin_width` | 0.091 | 0.091 | -0.0 | 2.0 | kinbreedte (vlak boven de kin) |
| PASS | `nose_projection` | 0.02544 | 0.026 | -0.56 | 2.0 | neusprojectie t.o.v. het gezicht |
| PASS | `nose_tip` | 0.939 | 0.939 | 0.0 | 2.0 | hoogte neuspunt (meest voorwaartse punt) |
| PASS | `nose_width` | 0.039 | 0.039 | 0.0 | 2.0 | neusbreedte |
| PASS | `mouth_line` | 0.91777 | 0.917 | 0.77 | 2.0 | midden mondlijn |
| PASS | `mouth_width` | 0.09 | 0.09 | 0.0 | 2.0 | mondbreedte in rust |
| PASS | `hair_width` | 0.346 | 0.34-0.36 |  | 2.0 | breedste punt haar, binnen de visuele range (v1.5.0) |
| PASS | `hair_wider_than_ears` | 0.047 | > 0.02 |  |  | haar duidelijk breder dan de oren (>= 20 mm) |
| PASS | `hair_volume_top` | 0.057 | 0.0572 | -0.2 | 2.0 | haarvolume boven de schedel |
| PASS | `hair_volume_back` | 0.026 | 0.026 | 0.0 | 3.0 | haarvolume achter |
| PASS | `hair_volume_temples` | 0.03023 | 0.0312 | -0.97 | 3.0 | haarvolume slapen (haarkap, zonder plukken) |
| PASS | `forelock_lowest_tip` | 1.0644 | 1.0644 | -0.0 | 2.0 | laagste voorlok = wenkbrauw + 0.10 H |
| PASS | `ears_free_of_hair` | 0 | 0 |  |  | aantal haar-vertices binnen het volume van de oren |
| PASS | `shoulder_line` | 0.793 | 0.793 | -0.0 | 2.0 | schouderlijn = bovenkant schouders (acromion) |
| PASS | `shoulder_width` | 0.26 | 0.26 | -0.0 | 2.0 | schouderbreedte acromion-acromion (romp + deltoïden, zonder armen) |
| PASS | `neck_length` | 0.065 | 0.065 | -0.0 | 2.0 | kin -> schouderlijn |
| PASS | `neck_width` | 0.104 | 0.104 | 0.0 | 2.0 | nekbreedte |
| PASS | `crotch` | 0.377 | 0.377 | 0.0 | 2.0 | laagste punt romp = kruis |
| PASS | `hips_width` | 0.221 | 0.221 | 0.0 | 2.0 | heupbreedte |
| PASS | `waist_width` | 0.2028 | 0.2028 | 0.0 | 3.0 | taillebreedte (smalste punt) |
| PASS | `upper_arm_L` | 0.172 | 0.172 | 0.0 | 2.0 | bovenarm gewricht -> elleboog |
| PASS | `forearm_L` | 0.151 | 0.151 | -0.0 | 2.0 | onderarm elleboog -> pols |
| PASS | `arm_angle_L` | 45.0 | 45.0 |  |  | bovenarm, graden onder de horizontaal — eenheid: graden |
| PASS | `shoulder_joint_L_z` | 0.7566 | 0.7566 | 0.0 | 2.0 | schoudergewricht: één armstraal onder de schouderlijn (v1.3.0) |
| PASS | `shoulder_joint_L_x` | 0.11492 | 0.11492 | 0.0 | 2.0 | schoudergewricht: bovencontour arm door het acromion |
| PASS | `elbow_L` | 0.63498 | 0.63498 | 0.0 | 2.0 | elleboog-hoogte (spec-constructie v1.3.0) |
| PASS | `wrist_L` | 0.52983 | 0.5282 | 1.62 | 2.0 | pols-hoogte (spec-constructie v1.3.0) — model heeft 10 graden elleboogbuiging (spec), constructie is gestrekt: verschil < 2 mm |
| PASS | `hand_length_L` | 0.094 | 0.094 | 0.0 | 2.0 | hand: pols -> middelvingertop |
| PASS | `palm_width_L` | 0.047 | 0.047 | 0.0 | 2.0 | handpalmbreedte (palm-object, zonder duim) |
| PASS | `upper_arm_R` | 0.172 | 0.172 | 0.0 | 2.0 | bovenarm gewricht -> elleboog |
| PASS | `forearm_R` | 0.151 | 0.151 | -0.0 | 2.0 | onderarm elleboog -> pols |
| PASS | `arm_angle_R` | 45.0 | 45.0 |  |  | bovenarm, graden onder de horizontaal — eenheid: graden |
| PASS | `shoulder_joint_R_z` | 0.7566 | 0.7566 | 0.0 | 2.0 | schoudergewricht: één armstraal onder de schouderlijn (v1.3.0) |
| PASS | `shoulder_joint_R_x` | 0.11492 | 0.11492 | 0.0 | 2.0 | schoudergewricht: bovencontour arm door het acromion |
| PASS | `elbow_R` | 0.63498 | 0.63498 | 0.0 | 2.0 | elleboog-hoogte (spec-constructie v1.3.0) |
| PASS | `wrist_R` | 0.52983 | 0.5282 | 1.62 | 2.0 | pols-hoogte (spec-constructie v1.3.0) — model heeft 10 graden elleboogbuiging (spec), constructie is gestrekt: verschil < 2 mm |
| PASS | `hand_length_R` | 0.094 | 0.094 | 0.0 | 2.0 | hand: pols -> middelvingertop |
| PASS | `palm_width_R` | 0.047 | 0.047 | 0.0 | 2.0 | handpalmbreedte (palm-object, zonder duim) |
| PASS | `knee_L` | 0.187 | 0.187 | 0.0 | 2.0 | midden kniegewricht |
| PASS | `ankle_L` | 0.065 | 0.065 | -0.0 | 2.0 | midden enkelgewricht (65 mm) |
| PASS | `shoe_length_L` | 0.195 | 0.195 | 0.0 | 2.0 | schoenlengte |
| PASS | `shoe_width_L` | 0.078 | 0.078 | -0.0 | 2.0 | schoenbreedte |
| PASS | `shoe_height_L` | 0.091 | 0.091 | -0.0 | 2.0 | schoenhoogte incl. kraag |
| PASS | `sole_thickness_L` | 0.021 | 0.021 | -0.0 | 2.0 | zooldikte |
| PASS | `knee_R` | 0.187 | 0.187 | 0.0 | 2.0 | midden kniegewricht |
| PASS | `ankle_R` | 0.065 | 0.065 | -0.0 | 2.0 | midden enkelgewricht (65 mm) |
| PASS | `shoe_length_R` | 0.195 | 0.195 | 0.0 | 2.0 | schoenlengte |
| PASS | `shoe_width_R` | 0.078 | 0.078 | -0.0 | 2.0 | schoenbreedte |
| PASS | `shoe_height_R` | 0.091 | 0.091 | -0.0 | 2.0 | schoenhoogte incl. kraag |
| PASS | `sole_thickness_R` | 0.021 | 0.021 | -0.0 | 2.0 | zooldikte |
| PASS | `symmetry_L_R` | 0.0 | 0.0 | 0.0 | 0.5 | grootste verschil bounding box links vs gespiegeld rechts |
