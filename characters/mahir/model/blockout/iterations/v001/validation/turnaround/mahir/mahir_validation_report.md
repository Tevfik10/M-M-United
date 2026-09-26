# Turnaround-validatie: mahir

- Resultaat: **FAIL**
- PASS 174 · FAIL 4 · WARN 0 · SKIP 0
- Validator v1.1.0, 2026-09-26T19:37:48Z

| Status | Check | Gemeten | Verwacht | Tolerantie | Omschrijving |
|---|---|---|---|---|---|
| FAIL | `body.front.lm.wrist` | 1714.4 | 1638.5 | 15.0 | wrist volgens spec |
| FAIL | `body.front.lm.elbow` | 1451.5 | 1371.6 | 15.0 | elbow volgens spec |
| FAIL | `body.back.lm.wrist` | 1714.4 | 1638.5 | 15.0 | wrist volgens spec |
| FAIL | `body.back.lm.elbow` | 1451.5 | 1371.6 | 15.0 | elbow volgens spec |
| PASS | `body.front.canvas` | 2400x3200 | 2400x3200 | exact | canvasafmetingen |
| PASS | `body.front.background` | 0.0 | 0.0 | 3.0 | hoeken = #C8C8C8 |
| PASS | `body.front.floor` | 3049.0 | 3050.0 | 15.0 | laagste pixel op de vloerlijn |
| PASS | `body.front.total_height` | 2936.0 | 2937.5 | 0.5% | totale lengte vloer -> haartop (px) |
| PASS | `body.front.hair_top` | 113.0 | 112.5 | 15.0 | hoogste pixel = haartop |
| PASS | `body.front.centerline` | 1199.5 | 1200.0 | 15.0 | silhouet gecentreerd op de middellijn |
| PASS | `body.front.crotch_auto` | 2107.0 | 2107.5 | 30.0 | kruis via middellijn-gat (ruime broeken kunnen afwijken) |
| PASS | `body.left.canvas` | 2400x3200 | 2400x3200 | exact | canvasafmetingen |
| PASS | `body.left.background` | 0.0 | 0.0 | 3.0 | hoeken = #C8C8C8 |
| PASS | `body.left.floor` | 3049.0 | 3050.0 | 15.0 | laagste pixel op de vloerlijn |
| PASS | `body.left.total_height` | 2937.0 | 2937.5 | 0.5% | totale lengte vloer -> haartop (px) |
| PASS | `body.left.hair_top` | 112.0 | 112.5 | 15.0 | hoogste pixel = haartop |
| PASS | `body.right.canvas` | 2400x3200 | 2400x3200 | exact | canvasafmetingen |
| PASS | `body.right.background` | 0.0 | 0.0 | 3.0 | hoeken = #C8C8C8 |
| PASS | `body.right.floor` | 3049.0 | 3050.0 | 15.0 | laagste pixel op de vloerlijn |
| PASS | `body.right.total_height` | 2937.0 | 2937.5 | 0.5% | totale lengte vloer -> haartop (px) |
| PASS | `body.right.hair_top` | 112.0 | 112.5 | 15.0 | hoogste pixel = haartop |
| PASS | `body.back.canvas` | 2400x3200 | 2400x3200 | exact | canvasafmetingen |
| PASS | `body.back.background` | 0.0 | 0.0 | 3.0 | hoeken = #C8C8C8 |
| PASS | `body.back.floor` | 3049.0 | 3050.0 | 15.0 | laagste pixel op de vloerlijn |
| PASS | `body.back.total_height` | 2937.0 | 2937.5 | 0.5% | totale lengte vloer -> haartop (px) |
| PASS | `body.back.hair_top` | 112.0 | 112.5 | 15.0 | hoogste pixel = haartop |
| PASS | `body.back.centerline` | 1199.5 | 1200.0 | 15.0 | silhouet gecentreerd op de middellijn |
| PASS | `body.back.crotch_auto` | 2107.0 | 2107.5 | 30.0 | kruis via middellijn-gat (ruime broeken kunnen afwijken) |
| PASS | `body.three_quarter.canvas` | 2400x3200 | 2400x3200 | exact | canvasafmetingen |
| PASS | `body.three_quarter.background` | 0.0 | 0.0 | 3.0 | hoeken = #C8C8C8 |
| PASS | `body.three_quarter.floor` | 3049.0 | 3050.0 | 15.0 | laagste pixel op de vloerlijn |
| PASS | `body.three_quarter.total_height` | 2937.0 | 2937.5 | 0.5% | totale lengte vloer -> haartop (px) |
| PASS | `body.three_quarter.hair_top` | 112.0 | 112.5 | 15.0 | hoogste pixel = haartop |
| PASS | `body.left_right.height` | 0.0 | 0.0 | 0.5% | left en right even hoog |
| PASS | `body.left_right.top` | 0.0 | 0.0 | 15.0 | left en right: zelfde haartop |
| PASS | `body.left_right.mirror_iou` | 0.98 | >= 0.85 |  | right gespiegeld om de middellijn valt samen met left (IoU) |
| PASS | `body.cross_view.hair_top` | 1.0 | 0.0 | 15.0 | haartop gelijk in 5 views |
| PASS | `body.cross_view.floor` | 0.0 | 0.0 | 15.0 | vloer gelijk in 5 views |
| PASS | `body.front.lm.floor` | 3050.0 | 3050.0 | 15.0 | floor volgens spec |
| PASS | `body.front.lm.ankle` | 2887.5 | 2887.5 | 15.0 | ankle volgens spec |
| PASS | `body.front.lm.knee` | 2582.5 | 2582.5 | 15.0 | knee volgens spec |
| PASS | `body.front.lm.crotch` | 2107.5 | 2107.5 | 15.0 | crotch volgens spec |
| PASS | `body.front.lm.shoulder_line` | 1067.5 | 1067.5 | 15.0 | shoulder_line volgens spec |
| PASS | `body.front.lm.chin` | 905.0 | 905.0 | 15.0 | chin volgens spec |
| PASS | `body.front.lm.eye_line` | 665.0 | 665.0 | 15.0 | eye_line volgens spec |
| PASS | `body.front.lm.skull_top` | 255.0 | 255.0 | 15.0 | skull_top volgens spec |
| PASS | `body.front.lm.hair_top` | 112.5 | 112.5 | 15.0 | hair_top volgens spec |
| PASS | `body.front.head_height` | 650.0 | 650.0 | 1.5% | hoofdhoogte H (kin - schedeltop) |
| PASS | `body.front.lm_vs_silhouette.hair_top` | 112.5 | 113.0 | 15.0 | geannoteerde haartop = hoogste pixel |
| PASS | `body.front.lm_vs_silhouette.floor` | 3050.0 | 3049.0 | 15.0 | geannoteerde vloer = laagste pixel |
| PASS | `body.left.lm.floor` | 3050.0 | 3050.0 | 15.0 | floor volgens spec |
| PASS | `body.left.lm.ankle` | 2887.5 | 2887.5 | 15.0 | ankle volgens spec |
| PASS | `body.left.lm.knee` | 2582.5 | 2582.5 | 15.0 | knee volgens spec |
| PASS | `body.left.lm.crotch` | 2107.5 | 2107.5 | 15.0 | crotch volgens spec |
| PASS | `body.left.lm.shoulder_line` | 1067.5 | 1067.5 | 15.0 | shoulder_line volgens spec |
| PASS | `body.left.lm.chin` | 905.0 | 905.0 | 15.0 | chin volgens spec |
| PASS | `body.left.lm.eye_line` | 665.0 | 665.0 | 15.0 | eye_line volgens spec |
| PASS | `body.left.lm.skull_top` | 255.0 | 255.0 | 15.0 | skull_top volgens spec |
| PASS | `body.left.lm.hair_top` | 112.5 | 112.5 | 15.0 | hair_top volgens spec |
| PASS | `body.left.head_height` | 650.0 | 650.0 | 1.5% | hoofdhoogte H (kin - schedeltop) |
| PASS | `body.left.lm_vs_silhouette.hair_top` | 112.5 | 112.0 | 15.0 | geannoteerde haartop = hoogste pixel |
| PASS | `body.left.lm_vs_silhouette.floor` | 3050.0 | 3049.0 | 15.0 | geannoteerde vloer = laagste pixel |
| PASS | `body.right.lm.floor` | 3050.0 | 3050.0 | 15.0 | floor volgens spec |
| PASS | `body.right.lm.ankle` | 2887.5 | 2887.5 | 15.0 | ankle volgens spec |
| PASS | `body.right.lm.knee` | 2582.5 | 2582.5 | 15.0 | knee volgens spec |
| PASS | `body.right.lm.crotch` | 2107.5 | 2107.5 | 15.0 | crotch volgens spec |
| PASS | `body.right.lm.shoulder_line` | 1067.5 | 1067.5 | 15.0 | shoulder_line volgens spec |
| PASS | `body.right.lm.chin` | 905.0 | 905.0 | 15.0 | chin volgens spec |
| PASS | `body.right.lm.eye_line` | 665.0 | 665.0 | 15.0 | eye_line volgens spec |
| PASS | `body.right.lm.skull_top` | 255.0 | 255.0 | 15.0 | skull_top volgens spec |
| PASS | `body.right.lm.hair_top` | 112.5 | 112.5 | 15.0 | hair_top volgens spec |
| PASS | `body.right.head_height` | 650.0 | 650.0 | 1.5% | hoofdhoogte H (kin - schedeltop) |
| PASS | `body.right.lm_vs_silhouette.hair_top` | 112.5 | 112.0 | 15.0 | geannoteerde haartop = hoogste pixel |
| PASS | `body.right.lm_vs_silhouette.floor` | 3050.0 | 3049.0 | 15.0 | geannoteerde vloer = laagste pixel |
| PASS | `body.back.lm.floor` | 3050.0 | 3050.0 | 15.0 | floor volgens spec |
| PASS | `body.back.lm.ankle` | 2887.5 | 2887.5 | 15.0 | ankle volgens spec |
| PASS | `body.back.lm.knee` | 2582.5 | 2582.5 | 15.0 | knee volgens spec |
| PASS | `body.back.lm.crotch` | 2107.5 | 2107.5 | 15.0 | crotch volgens spec |
| PASS | `body.back.lm.shoulder_line` | 1067.5 | 1067.5 | 15.0 | shoulder_line volgens spec |
| PASS | `body.back.lm.skull_top` | 255.0 | 255.0 | 15.0 | skull_top volgens spec |
| PASS | `body.back.lm.hair_top` | 112.5 | 112.5 | 15.0 | hair_top volgens spec |
| PASS | `body.back.lm_vs_silhouette.hair_top` | 112.5 | 112.0 | 15.0 | geannoteerde haartop = hoogste pixel |
| PASS | `body.back.lm_vs_silhouette.floor` | 3050.0 | 3049.0 | 15.0 | geannoteerde vloer = laagste pixel |
| PASS | `body.three_quarter.lm.floor` | 3050.0 | 3050.0 | 15.0 | floor volgens spec |
| PASS | `body.three_quarter.lm.ankle` | 2887.5 | 2887.5 | 15.0 | ankle volgens spec |
| PASS | `body.three_quarter.lm.knee` | 2582.5 | 2582.5 | 15.0 | knee volgens spec |
| PASS | `body.three_quarter.lm.crotch` | 2107.5 | 2107.5 | 15.0 | crotch volgens spec |
| PASS | `body.three_quarter.lm.shoulder_line` | 1067.5 | 1067.5 | 15.0 | shoulder_line volgens spec |
| PASS | `body.three_quarter.lm.chin` | 905.0 | 905.0 | 15.0 | chin volgens spec |
| PASS | `body.three_quarter.lm.eye_line` | 665.0 | 665.0 | 15.0 | eye_line volgens spec |
| PASS | `body.three_quarter.lm.skull_top` | 255.0 | 255.0 | 15.0 | skull_top volgens spec |
| PASS | `body.three_quarter.lm.hair_top` | 112.5 | 112.5 | 15.0 | hair_top volgens spec |
| PASS | `body.three_quarter.head_height` | 650.0 | 650.0 | 1.5% | hoofdhoogte H (kin - schedeltop) |
| PASS | `body.three_quarter.lm_vs_silhouette.hair_top` | 112.5 | 112.0 | 15.0 | geannoteerde haartop = hoogste pixel |
| PASS | `body.three_quarter.lm_vs_silhouette.floor` | 3050.0 | 3049.0 | 15.0 | geannoteerde vloer = laagste pixel |
| PASS | `body.cross_view.lm.ankle` | 0.0 | 0.0 | 15.0 | ankle gelijk in 5 views |
| PASS | `body.cross_view.lm.chin` | 0.0 | 0.0 | 15.0 | chin gelijk in 4 views |
| PASS | `body.cross_view.lm.crotch` | 0.0 | 0.0 | 15.0 | crotch gelijk in 5 views |
| PASS | `body.cross_view.lm.elbow` | 0.0 | 0.0 | 15.0 | elbow gelijk in 2 views |
| PASS | `body.cross_view.lm.eye_line` | 0.0 | 0.0 | 15.0 | eye_line gelijk in 4 views |
| PASS | `body.cross_view.lm.floor` | 0.0 | 0.0 | 15.0 | floor gelijk in 5 views |
| PASS | `body.cross_view.lm.hair_top` | 0.0 | 0.0 | 15.0 | hair_top gelijk in 5 views |
| PASS | `body.cross_view.lm.knee` | 0.0 | 0.0 | 15.0 | knee gelijk in 5 views |
| PASS | `body.cross_view.lm.shoulder_line` | 0.0 | 0.0 | 15.0 | shoulder_line gelijk in 5 views |
| PASS | `body.cross_view.lm.skull_top` | 0.0 | 0.0 | 15.0 | skull_top gelijk in 5 views |
| PASS | `body.cross_view.lm.wrist` | 0.0 | 0.0 | 15.0 | wrist gelijk in 2 views |
| PASS | `head.front.canvas` | 2400x2400 | 2400x2400 | exact | canvasafmetingen |
| PASS | `head.front.background` | 0.0 | 0.0 | 3.0 | hoeken = #C8C8C8 |
| PASS | `head.front.hair_top` | 248.0 | 248.0 | 12.0 | hoogste pixel = haartop |
| PASS | `head.front.centerline` | 1199.5 | 1200.0 | 36.0 | silhouet gecentreerd op de middellijn |
| PASS | `head.left.canvas` | 2400x2400 | 2400x2400 | exact | canvasafmetingen |
| PASS | `head.left.background` | 0.0 | 0.0 | 3.0 | hoeken = #C8C8C8 |
| PASS | `head.left.hair_top` | 248.0 | 248.0 | 12.0 | hoogste pixel = haartop |
| PASS | `head.right.canvas` | 2400x2400 | 2400x2400 | exact | canvasafmetingen |
| PASS | `head.right.background` | 0.0 | 0.0 | 3.0 | hoeken = #C8C8C8 |
| PASS | `head.right.hair_top` | 248.0 | 248.0 | 12.0 | hoogste pixel = haartop |
| PASS | `head.back.canvas` | 2400x2400 | 2400x2400 | exact | canvasafmetingen |
| PASS | `head.back.background` | 0.0 | 0.0 | 3.0 | hoeken = #C8C8C8 |
| PASS | `head.back.hair_top` | 248.0 | 248.0 | 12.0 | hoogste pixel = haartop |
| PASS | `head.back.centerline` | 1199.5 | 1200.0 | 36.0 | silhouet gecentreerd op de middellijn |
| PASS | `head.three_quarter.canvas` | 2400x2400 | 2400x2400 | exact | canvasafmetingen |
| PASS | `head.three_quarter.background` | 0.0 | 0.0 | 3.0 | hoeken = #C8C8C8 |
| PASS | `head.three_quarter.hair_top` | 248.0 | 248.0 | 12.0 | hoogste pixel = haartop |
| PASS | `head.left_right.height` | 0.0 | 0.0 | 0.5% | left en right even hoog |
| PASS | `head.left_right.top` | 0.0 | 0.0 | 12.0 | left en right: zelfde haartop |
| PASS | `head.left_right.mirror_iou` | 1.0 | >= 0.85 |  | right gespiegeld om de middellijn valt samen met left (IoU) |
| PASS | `head.cross_view.hair_top` | 0.0 | 0.0 | 36.0 | haartop gelijk in 5 views |
| PASS | `head.front.lm.hair_top` | 248.0 | 248.0 | 12.0 | hair_top volgens spec |
| PASS | `head.front.lm.skull_top` | 590.0 | 590.0 | 12.0 | skull_top volgens spec |
| PASS | `head.front.lm.eye_line` | 1574.0 | 1574.0 | 12.0 | eye_line volgens spec |
| PASS | `head.front.lm.nose_tip` | 1838.0 | 1838.0 | 12.0 | nose_tip volgens spec |
| PASS | `head.front.lm.mouth_line` | 1964.0 | 1964.0 | 12.0 | mouth_line volgens spec |
| PASS | `head.front.lm.chin` | 2150.0 | 2150.0 | 12.0 | chin volgens spec |
| PASS | `head.front.lm.ear_top` | 1370.0 | 1370.0 | 12.0 | ear_top volgens spec |
| PASS | `head.front.lm.ear_bottom` | 1838.0 | 1838.0 | 12.0 | ear_bottom volgens spec |
| PASS | `head.front.head_height` | 1560.0 | 1560.0 | 1.5% | hoofdhoogte H (kin - schedeltop) |
| PASS | `head.front.lm_vs_silhouette.hair_top` | 248.0 | 248.0 | 12.0 | geannoteerde haartop = hoogste pixel |
| PASS | `head.left.lm.hair_top` | 248.0 | 248.0 | 12.0 | hair_top volgens spec |
| PASS | `head.left.lm.skull_top` | 590.0 | 590.0 | 12.0 | skull_top volgens spec |
| PASS | `head.left.lm.eye_line` | 1574.0 | 1574.0 | 12.0 | eye_line volgens spec |
| PASS | `head.left.lm.nose_tip` | 1838.0 | 1838.0 | 12.0 | nose_tip volgens spec |
| PASS | `head.left.lm.mouth_line` | 1964.0 | 1964.0 | 12.0 | mouth_line volgens spec |
| PASS | `head.left.lm.chin` | 2150.0 | 2150.0 | 12.0 | chin volgens spec |
| PASS | `head.left.lm.ear_top` | 1370.0 | 1370.0 | 12.0 | ear_top volgens spec |
| PASS | `head.left.lm.ear_bottom` | 1838.0 | 1838.0 | 12.0 | ear_bottom volgens spec |
| PASS | `head.left.head_height` | 1560.0 | 1560.0 | 1.5% | hoofdhoogte H (kin - schedeltop) |
| PASS | `head.left.lm_vs_silhouette.hair_top` | 248.0 | 248.0 | 12.0 | geannoteerde haartop = hoogste pixel |
| PASS | `head.right.lm.hair_top` | 248.0 | 248.0 | 12.0 | hair_top volgens spec |
| PASS | `head.right.lm.skull_top` | 590.0 | 590.0 | 12.0 | skull_top volgens spec |
| PASS | `head.right.lm.eye_line` | 1574.0 | 1574.0 | 12.0 | eye_line volgens spec |
| PASS | `head.right.lm.nose_tip` | 1838.0 | 1838.0 | 12.0 | nose_tip volgens spec |
| PASS | `head.right.lm.mouth_line` | 1964.0 | 1964.0 | 12.0 | mouth_line volgens spec |
| PASS | `head.right.lm.chin` | 2150.0 | 2150.0 | 12.0 | chin volgens spec |
| PASS | `head.right.lm.ear_top` | 1370.0 | 1370.0 | 12.0 | ear_top volgens spec |
| PASS | `head.right.lm.ear_bottom` | 1838.0 | 1838.0 | 12.0 | ear_bottom volgens spec |
| PASS | `head.right.head_height` | 1560.0 | 1560.0 | 1.5% | hoofdhoogte H (kin - schedeltop) |
| PASS | `head.right.lm_vs_silhouette.hair_top` | 248.0 | 248.0 | 12.0 | geannoteerde haartop = hoogste pixel |
| PASS | `head.back.lm.hair_top` | 248.0 | 248.0 | 12.0 | hair_top volgens spec |
| PASS | `head.back.lm.skull_top` | 590.0 | 590.0 | 12.0 | skull_top volgens spec |
| PASS | `head.back.lm.ear_top` | 1370.0 | 1370.0 | 12.0 | ear_top volgens spec |
| PASS | `head.back.lm.ear_bottom` | 1838.0 | 1838.0 | 12.0 | ear_bottom volgens spec |
| PASS | `head.back.lm_vs_silhouette.hair_top` | 248.0 | 248.0 | 12.0 | geannoteerde haartop = hoogste pixel |
| PASS | `head.three_quarter.lm.hair_top` | 248.0 | 248.0 | 12.0 | hair_top volgens spec |
| PASS | `head.three_quarter.lm.skull_top` | 590.0 | 590.0 | 12.0 | skull_top volgens spec |
| PASS | `head.three_quarter.lm.eye_line` | 1574.0 | 1574.0 | 12.0 | eye_line volgens spec |
| PASS | `head.three_quarter.lm.nose_tip` | 1838.0 | 1838.0 | 12.0 | nose_tip volgens spec |
| PASS | `head.three_quarter.lm.mouth_line` | 1964.0 | 1964.0 | 12.0 | mouth_line volgens spec |
| PASS | `head.three_quarter.lm.chin` | 2150.0 | 2150.0 | 12.0 | chin volgens spec |
| PASS | `head.three_quarter.head_height` | 1560.0 | 1560.0 | 1.5% | hoofdhoogte H (kin - schedeltop) |
| PASS | `head.three_quarter.lm_vs_silhouette.hair_top` | 248.0 | 248.0 | 12.0 | geannoteerde haartop = hoogste pixel |
| PASS | `head.cross_view.lm.chin` | 0.0 | 0.0 | 36.0 | chin gelijk in 4 views |
| PASS | `head.cross_view.lm.ear_bottom` | 0.0 | 0.0 | 36.0 | ear_bottom gelijk in 4 views |
| PASS | `head.cross_view.lm.ear_top` | 0.0 | 0.0 | 36.0 | ear_top gelijk in 4 views |
| PASS | `head.cross_view.lm.eye_line` | 0.0 | 0.0 | 36.0 | eye_line gelijk in 4 views |
| PASS | `head.cross_view.lm.hair_top` | 0.0 | 0.0 | 36.0 | hair_top gelijk in 5 views |
| PASS | `head.cross_view.lm.mouth_line` | 0.0 | 0.0 | 36.0 | mouth_line gelijk in 4 views |
| PASS | `head.cross_view.lm.nose_tip` | 0.0 | 0.0 | 36.0 | nose_tip gelijk in 4 views |
| PASS | `head.cross_view.lm.skull_top` | 0.0 | 0.0 | 36.0 | skull_top gelijk in 5 views |
