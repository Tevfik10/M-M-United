# Mahir sculpt head: geometrie vs spec v1.5.0

Validator 1.0.0, sculpt v002_art_directed (pass 2B.2), tolerantie 2.0 mm.

**45 PASS / 0 WARNING / 0 FAIL** (4 INFO)

| Check | Status | Gemeten | Verwacht | Δ mm | Wat | Noot |
|---|---|---|---|---|---|---|
| chin | PASS | 0.858 | 0.858 | 0.0 | laagste punt van de kin (voorkant, zonder nek) |  |
| skull_top | PASS | 1.11784 | 1.118 | -0.16 | hoogste punt schedel (zonder haar) |  |
| head_height_H | PASS | 0.25984 | 0.26 | -0.16 | hoofdhoogte H |  |
| head_width | PASS | 0.22584 | 0.226 | -0.16 | hoofdbreedte zonder oren (breedste doorsnede huid) |  |
| widest_cheek_between_nose_and_eye | PASS | 0.09 | 0.077 .. 0.128 |  | midden van de breedste gezichtsband boven de kin (m) |  |
| lower_face_width_at_mouth | PASS | 0.9974 | >= 0.93 |  | gezichtsbreedte op mondhoogte / fw |  |
| chin_width | PASS | 0.09212 | 0.091 | 1.12 | kinbreedte (doorsnede op t = 0.04, vóór de nek) |  |
| nose_tip | PASS | 0.93835 | 0.939 | -0.65 | hoogte neuspunt (meest voorwaartse punt van de huid) |  |
| nose_tip_centered | PASS | -0.0 | 0.0 | -0.0 | neuspunt op de middellijn |  |
| nose_projection | PASS | 0.02545 | 0.026 | -0.55 | neusprojectie t.o.v. het gezichtsvlak | gezichtsvlak gemeten vlak vóór het samensmelten (neus + hoofd zijn daarna één huid) |
| nose_width | PASS | 0.039 | 0.039 | 0.0 | neusbreedte | gemeten op de neusvorm vlak vóór het samensmelten; daarna vloeit de neus in de wangen |
| head_depth | PASS | 0.26467 | 0.265 | -0.33 | diepte neuspunt -> achterhoofd |  |
| eye_gap | PASS | 0.06 | 0.06 | 0.0 | afstand tussen de ogen |  |
| eye_line_L | PASS | 0.982 | 0.982 | -0.0 | midden oog = ooglijn |  |
| eye_width_L | PASS | 0.06 | 0.06 | 0.0 | oogbreedte E |  |
| eye_visible_opening_L | PASS | 0.04433 | 0.0444 | -0.07 | zichtbare oogopening tussen de huidranden (0.74E) |  |
| upper_lid_rest_L | PASS | 0.00179 | -0.05 iris .. +0.002 m | 1.79 | bovenlid-huidrand t.o.v. iris-bovenkant (rustvorm) |  |
| lower_lid_rest_L | PASS | 0.00174 | 0.0-0.002 | 1.74 | onderlid-huidrand 0-2 mm onder de iris |  |
| visible_sclera_above_iris_L | INFO | 0.00019 | None |  | zichtbaar wit boven de iris ná de wimperlijn (m) | wimperlijn is een apart object; de gemeten lidrand (huid) blijft spec |
| brow_length_L | PASS | 0.078 | 0.078 | 0.0 | lengte wenkbrauw |  |
| brow_center_above_eye_L | PASS | 0.04856 | 0.0474 | 1.16 | wenkbrauwmidden boven de ooglijn |  |
| eye_line_R | PASS | 0.982 | 0.982 | -0.0 | midden oog = ooglijn |  |
| eye_width_R | PASS | 0.06 | 0.06 | 0.0 | oogbreedte E |  |
| eye_visible_opening_R | PASS | 0.04432 | 0.0444 | -0.08 | zichtbare oogopening tussen de huidranden (0.74E) |  |
| upper_lid_rest_R | PASS | 0.00177 | -0.05 iris .. +0.002 m | 1.77 | bovenlid-huidrand t.o.v. iris-bovenkant (rustvorm) |  |
| lower_lid_rest_R | PASS | 0.00174 | 0.0-0.002 | 1.74 | onderlid-huidrand 0-2 mm onder de iris |  |
| visible_sclera_above_iris_R | INFO | 0.00019 | None |  | zichtbaar wit boven de iris ná de wimperlijn (m) | wimperlijn is een apart object; de gemeten lidrand (huid) blijft spec |
| brow_length_R | PASS | 0.078 | 0.078 | 0.0 | lengte wenkbrauw |  |
| brow_center_above_eye_R | PASS | 0.04856 | 0.0474 | 1.16 | wenkbrauwmidden boven de ooglijn |  |
| mouth_line | PASS | 0.9174 | 0.917 | 0.4 | midden mondlijn |  |
| mouth_width | PASS | 0.09 | 0.09 | -0.0 | mondbreedte in rust |  |
| head_width_with_ears | PASS | 0.299 | 0.299 | -0.0 | hoofdbreedte met oren |  |
| ear_height_L | PASS | 0.078 | 0.078 | 0.0 | oorhoogte (78 mm, gelockt) |  |
| ear_bottom_L | PASS | 0.033 | 0.028 .. 0.052 |  | onderkant oor boven de kin (voorlopige range) |  |
| ear_top_L | PASS | 0.111 | 0.106 .. 0.13 |  | bovenkant oor boven de kin (voorlopige range) |  |
| ear_protrusion_L | PASS | 0.0365 | 0.036 | 0.5 | oor steekt uit t.o.v. de schedelzijde |  |
| ear_height_R | PASS | 0.078 | 0.078 | 0.0 | oorhoogte (78 mm, gelockt) |  |
| ear_bottom_R | PASS | 0.033 | 0.028 .. 0.052 |  | onderkant oor boven de kin (voorlopige range) |  |
| ear_top_R | PASS | 0.111 | 0.106 .. 0.13 |  | bovenkant oor boven de kin (voorlopige range) |  |
| ear_protrusion_R | PASS | 0.0365 | 0.036 | 0.5 | oor steekt uit t.o.v. de schedelzijde |  |
| ear_bottom_chosen | INFO | 0.033 | None |  | gekozen onderkant oor boven de kin (m) |  |
| hair_width | PASS | 0.35 | 0.338 .. 0.362 |  | haarbreedte binnen de visuele range (m) |  |
| hair_width_chosen | INFO | 0.35 | None |  | gekozen haarbreedte (m) |  |
| hair_wider_than_ears | PASS | 0.051 | > 0.02 |  | haar duidelijk breder dan de oren (m) |  |
| hair_top | PASS | 1.175 | 1.175 | -0.0 | hoogste punt haar |  |
| hair_volume_top | PASS | 0.05716 | 0.0572 | -0.04 | haarvolume boven de schedel |  |
| hair_volume_back | PASS | 0.02752 | 0.026 | 1.52 | haarvolume achter |  |
| forelock_lowest_tip | PASS | 1.0644 | 1.0644 | -0.0 | laagste voorlok = wenkbrauw-bovenkant + 0.10 H |  |
| ears_free_of_hair | PASS | 0 | 0 |  | haar-vertices binnen het oorvolume |  |
