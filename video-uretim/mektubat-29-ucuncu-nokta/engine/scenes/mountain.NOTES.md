# scenes/mountain.js — notes (v8, third revision to the client's rules)

The saints on the hard road, then the praise at the summit, still in the storm. Global time range **t ∈ [41.8, 54.9]**.
API unchanged: `init()` builds every sprite and pre-warms 9 frames; `draw(ctx, t)` paints the whole opaque frame.
`t ≤ 42.16` gives uniform `#161D2E` (so the integrator's 41.9–42.1 dissolve from the lamps' night is seamless), and
`t ≥ 54.6` gives uniform `#F4EBD8`. The module draws no text. The only humans are rig.js men: our man (360 world px) and
six small men on the switchbacks (35–58 px).

## v8 changes (guide A, C2-9, C2-10, C3; brief of 25 Nov)
- **No lantern anywhere.** The parable's lamp is never given to the saints (C3). Deleted: `paintLantern` and its
  constants/sprites, the swing pendulum (`buildSwing`, `swingAt`, `windAt`), the fist clip, the lantern's glow, ground
  light pool and warm clip-redraw passes on his figure, `tinyLight`, the small lanterns of all saints, `GROUND_CLIP`.
- **Light: overcast late afternoon, soft natural ambient light.** New palette `C` (muted grey-blue sky, a little lighter
  and warmer toward the horizon, no sunset glow; slate massif/hills). Storm colours lifted (`stormD` #434A5C) and the
  ground multiply lowered (0.34) so the storm reads as a dark day, never night. Ambient tint on him: `#5C6380` 17 % →
  `#4B5367` 27 % in the storm. Nothing lights any person; no glow anywhere.
- **Opening:** the night veil, the radial "lit by the lantern" darkness and the flame catching are gone. A plain
  full-frame dissolve from `#161D2E` over 42.16 → 42.52 (inOutSine), fully visible by "İşte" (42.49). The opening shot is
  a medium/full shot (`Z_CLOSE` 4.3) anchored on **his near hand on the bundle strap at his chest**; he stands with the
  ibrik hanging from his far hand; the camera pulls back 42.7–44.3 to the establishing shot as before.
- **His hands.** Near hand: holds the bundle strap where it crosses his chest (`strapGrip`, `STRAP_A3`) from the first
  frame to the summit; it dips with the strap when the soaked bundle sinks (`sinkAt`). The chest strap is drawn behind
  his fist (the hand is cut out of the strap). Far hand: holds the ibrik from the first frame (it no longer paints into
  his hand), pours, carries it.
- **Summit, no squat** (it only existed for the lantern): a small bow (`T_BOW` 51.0–51.66, lean +0.3, hip drop 0.045 S)
  sets the ibrik on the boulder (moved closer: x0 = hipEnd + 0.15 S); the near hand lifts the strap off the shoulder
  (51.30–51.44), lets the bundle down behind him (51.44–51.64), lets go 51.67, arm hangs by 51.86; arms down for a beat;
  du'a 51.90 → 52.55 (unchanged `duaSpec`, `DUA_N/F`). The set-down arm moves are blended in **joint space**
  (`specTo` + `mixSpec`), so the elbow stays low and the forearm sweeps down and back (the wrist-IK path made a
  "hand on hip" pose mid-way). While the bundle is lowered its strap is drawn behind his body (`drawBundleState(…, 'strap')`
  before the man, the bundle after), so it runs from behind him into his fist.
- **The small saints:** no lanterns, no lights; plain walking figures with both arms swinging (`tinyWalker`), present from
  the first frame at full opacity; the storm haze later hides them together with the massif (the old extra `1 − storm`
  fade is gone). The mist "glimmers" (47.5–51.0) are deleted.
- **Ridge saints removed.** The three du'a figures on the neighbouring ridges could only enter with the ridges' fade
  (an apparition). The ridges themselves stay as landscape and now darken in **with the storm itself** (alpha =
  `stormAmt`, 46.2–47.1, together with the banks and the haze that hide the massif), not near the summit (no "mist
  clearing" for him). The plural of "ehl-i velâyet / diyorlar" is carried by the six men on the trail.
- **Path not a road to the sky:** the switchback trail (`ZIG`) now ends at the col between the two peaks (a pass), not at
  the peak tip.
- **No symbols of complaint.** The sigh-cloud and the grumble scrawl that the wind tore away, and the gust streaks, are
  deleted: they literalised "şikâyet bulutları dağılır", which the guide forbids (A2, C2-9). "Nazlanmıyorlar, şekvâ
  etmiyorlar" is shown by his bearing only (he straightens under the same load, head level, calm even pace).
- **No miracle growth:** the watered sapling no longer perks up, greens or buds (natural events at natural speed); the
  soil darkens where the water lands, the leaves stir in the wind.
- **The storm goes on unchanged to the end:** the calming at 50.6–51.5 (`calmAmt`) is removed, and the lightning
  (bolt, lit cloud variants, screen flash) is removed (light from the sky).
- **The praise (51.8–54.4):** eye-level, steady camera (`SUM_SY` 712, `SUM_Z` 1.74 held from 51.75 to 54.6, no push-in).
  His feet, the bundle and the ibrik boulder stand on a ground line at **y ≈ 1030**. The neighbouring ridges were lifted
  (`SR_DY` −420, near ridges reshaped so their ends slope down below the ground line) so their crests sit at about his
  eye level: he stands among the ridges, not against the sky. Head slightly bowed, palms open at chest height.
- **Text band (y 1080–1530) during 51.6–54.4:** the plain dark mountain face below the summit; a dark flat wash over it
  (51.0–51.6, alpha 0.4); no rocks there; rain erased 94 % over 1070–1545 with soft edges and **fully** in 1100–1515.
  Measured on raw frames 51.6–54.15: band luminance **0.181**, SD 0.021, mean |horizontal gradient| 0.0004; upper sky
  (y 0–450) **0.308** at every sample (no brightening).
- **Ending unchanged:** flat dissolve to cream 54.2 → 54.6, uniform `#F4EBD8` from 54.6.
- **Motion check:** clip 50.8–52.8 (`work/rev3_prev/clip_summit.mp4`), frame differences in the figure region: no
  single-frame spikes (rain dominates the differences). render.mjs 1 worker ≈ 0.69 s/frame.
- **Backup of v7:** `work/rev3_backup/mountain.js`, `mountain.NOTES.md`. v8 previews: `work/rev3_prev/fin/`, sheet
  `work/rev3_prev/sheet_mountain.png`.

## Beat sheet (video seconds, v8)
| t | word | picture |
|---|---|---|
| ≤42.16 | – | uniform `#161D2E` (the lamps' night) |
| 42.16–42.52 | İşte 42.49 | plain dissolve in: he stands at the foot of the path, hand on the strap at his chest, ibrik in the other hand, bundle on his back; overcast late afternoon |
| 42.7–44.3 | bu sırra binaen | pull-back to the establishing shot; six small men already walking up the switchbacks toward the col |
| 43.82–44.75 | ehl-i velayet | he looks ahead up the trail |
| 44.22 | – | first step |
| 44.95–45.62 | hizmet | he pours water on the dry sapling; the soil darkens |
| 45.75–46.5 | meşakkat | steep rocky path, camera tilts, lean follows the slope |
| 46.2–47.1 | musibet | the storm rolls in (banks, haze, rain); the neighbouring ridges darken in with it |
| 46.95–47.6 | külfeti | the bundle soaks dark, sinks and settles; he dips and leans more; his hand on the strap dips with it |
| 47.95–48.6 | hoş görüyorlar | he straightens and lifts his head level, calm even pace; the storm goes on |
| 49–51 | nazlanmıyorlar, şekva etmiyorlar | he keeps walking calmly in the rain (bearing only) |
| 50.3–51.75 | – | camera pushes in to the summit framing |
| 50.95–51.31 | – | walk ends on the summit, closing step |
| 51.0–51.66 | – | small bow: the far hand sets the ibrik on the boulder (51.30); the near hand lifts the strap off and lets the bundle down behind him (lands 51.64, lets go 51.67) |
| 51.67–51.9 | – | arms hang relaxed; he stands |
| 51.90–52.55 | Elhamdülillâhi 51.82 | du'a: elbows fold first, then forearms ~35–42° up, open palms at chest height, head slightly bowed; held to 54.2 in the rain |
| 54.20–54.60 | – | flat uniform dissolve to `#F4EBD8`; hold to 54.9 |

(The sections below describe v7 and earlier. Where they mention the lantern, its light, swing or squat, the night
veil, the saints' lanterns or glimmers, the ridge saints, the sigh/grumble, the storm calming or the lightning, the v8
notes above supersede them.)


The saints on the hard road, then the praise at the summit, still in the storm. Global time range **t ∈ [41.8, 54.9]**.
API: `init()` builds every sprite and the lantern-swing table, then pre-warms by drawing 9 representative frames on a
scratch canvas (runs once). `draw(ctx, t)` paints the whole opaque frame. `t ≤ 42.3` gives uniform `#161D2E`, and
`t ≥ 54.6` gives uniform `#F4EBD8`. The module draws no text. The only humans are rig.js men: our man (size 360 world
px), six tiny saints on the switchbacks (35–58 px), and three tiny saints on the summit ridges (62–72 px).
Backups in `../work/rev_mountain/`: v5 (`mountain_v5_backup.*`) and v6 (`mountain_v6_backup.js`,
`mountain_v6_backup.NOTES.md`, `mountain_tl_v6_backup.js`).

## v7 changes (answers to the compliance review of v6)
- **The lantern is never in front of his raised hands (rule 1).** At the summit he crouches once (a deep squat, hip
  drop 0.258 S, 51.0→51.36, hold, up 51.50→51.84).
  - Near hand: the lantern goes back first, then down, and stands on the ground just behind his heel
    (`SLAB.lampX` = hipEnd − 0.10 S, `lampY` = ground). The hand reaches it exactly (grip − placed = 0 px from 51.33).
  - Far hand: the ibrik goes onto the boulder ahead, which moved forward (x0 = hipEnd + 0.26 S, `ibrikX` = x0 + 0.13 S).
  - Bundle: the far hand takes the strap and lets the bundle down onto the ground behind him (`bundleX` = hipEnd
    − 0.33 S), then lets go at 51.66. He rises and stands for a beat with his arms down.
  - Light: the lantern's air rings are gone. The lit pass has one constant size (the ×1.45 enlargement is removed), so
    once the lantern is down its light reaches only his legs, never his hands or face.
  - In front of his hands there is only the dark storm, plus the ibrik on the boulder, lower and further ahead.
- **Du'a pose (F8) and how the hands rise (F1).** `DUA_N {sh 0.18, el 2.12, wr 0}` and `DUA_F {sh 0.40, el 1.78,
  wr 0.05}` (variant 3 of the `?pose` sheet).
  - Forearms are 35–42° above horizontal, open palms up/toward the face at chest height, and the far hand sits a little
    higher and further forward, so both palms read. The head is slightly bowed.
  - `duaSpec` blends from relaxed: the elbow folds first, with the upper arm tucked back by up to 0.14 rad, so the hands
    rise close to the chest. The upper arm comes forward only at the end. The rise runs 51.90→52.55.
  - The ridge saints use the same pose and blend.
- **No orbs or haloes on the saints (F2).** The `lampRings`/`lightRings` discs are deleted from the module.
  - Every small lantern now gets `tinyLight`: a 2–3 px flame dot plus a faint `glow` (radius 0.08·size, alpha 0.32).
  - The trail saints hold the lantern out ahead (`lampW` = shoulder + (0.21, 0.22)·size), so nothing glows over a body.
  - They are on the trail from the start and are revealed only by the even night lift (42.95–44.05): no scale-pop, no
    figure fade-in, no `ap` times.
  - The mist glimmers (47.5–51.0) are dim mist-tinted figures with their small lanterns, not floating lights.
- **No star sparkles (F3).** The stars are removed entirely (`STARS`/`drawStars` deleted). The dusk sky is plain.
- **The man's lantern has no ring discs (F4).** Only its small soft `glow` (0.12 S, alpha 0.2), the warm clip-redraw on
  his figure, and the ground pool remain.
- **Ridge saints are not apparitions (F5).** They are part of the ridges: drawn with the same alpha as `mtn_sridges`
  during its mist emergence (49.9–51.1), standing with their lanterns set down behind them. At 52.35/52.55/52.75 only
  their arms rise into du'a.
- **No pops at the set-down (F6).** The light pool is always on the ground under the glass. Its size and strength are a
  continuous function of the glass height, so it grows a little smaller and stronger as the lantern comes down. The
  placed lantern's contact shadow fades in over 51.26–51.38. There are no rings and no lit-radius switch.
- **No torso snap (F7).** The walking lean eases out over 50.95–51.75 (`0.055·(1 − seg)`) plus 0.06·squat. Probed
  torso: 0.054 → 0.089 (bottom of the squat) → 0.000, monotone, with no 1-frame jumps.
- **Bundle lowering (F9).** The far hand stays only 0.07 S behind the hip (no hyper-extended reach). The strap is a
  sagging curve: sag 0.12·length while the bundle hangs, 0.3·length once it rests. After he lets go, the strap settles
  onto the ground (blend over 51.64–51.78).
- **Opening (F10).** The night veil is 1.0 until the flame catches, then 0.95. The lantern's alpha starts with the
  flame (42.38). The flame catching reveals the lantern and then him. Nothing shows before it.
- **Grumble readable (F11).** The scrawl is 0.19 S (was 0.13), with an 8 px stroke. It sits beside him, ahead of his
  head and a little above it (head + (0.43, −0.10) S), never at his mouth.
- **Silver lining (F12).** Bank A's lighter top-edge tone is darkened from `#727E97` to `#626D87`. This is constant
  over the whole storm, not tied to the praise.
- **Rocks.** None are painted where the lantern and the bundle are set down: the exclusion is hipEnd − 0.5 S …
  SLAB.x1 + 40.
- **Lantern design.** `paintLantern` and its constants were re-checked in v7: still byte-identical to `scenes/lamps.js`
  as of its 13:56 save.

## Earlier history (v6, first revision to the client's rules)
- **Lantern instead of kandil (a).** The spouted, Aladdin-like kandil is gone from the man and from all the saints.
  Everyone now carries the Ottoman brass-and-glass lantern (fener) of the lamps shot. `paintLantern` is ported verbatim
  from `scenes/lamps.js` v7, including its `LT/DOME/KB/KSPR` constants; it was last synced on 25 Nov 13:44, after lamps
  added the side-pane highlight and darkened the oil font. If lamps.js changes the lantern again, copy the function and constants again.
  - Carry: the man holds it by its plain top ring. The near arm hangs forward with a 'grip' fist and the lantern sits
    beside the near knee.
  - Fist over the ring: the lantern is drawn after the man, clipped with the exact rig 'grip' hand polygon
    (`fistPath`), so the fist closes over the ring.
  - Swing: a damped pendulum, integrated once in `init` (`buildSwing`, 240 Hz, fully deterministic). It is driven by
    the hand's own acceleration from the gait, starting, stopping and the set-down, plus the storm wind and the 50.5
    gust. Peaks: about 0.15 rad while walking, 0.25 rad at 45.9 as he speeds up after the pour, about 0.15 rad in the
    storm.
  - Set-down: the swing is steadied to rest over 50.88–51.24.
  - Flame: the flame stays upright inside the glass, so it counter-leans when the lantern tilts. The glass shelters it
    and the wind barely moves it.
  - Tiny lanterns: the saints use a low-resolution copy (`mtn_lantern_s`).
- **No eternity ring, no aura (b).** `drawEternity` is removed, and so are the old opening "reveal" rings.
  - The big amber rings that used to sit behind his body are gone.
  - The rain no longer has a clear oval around him (it read as an aura).
  - The only light on him is his lantern: two stepped warm clip-redraws around the lantern's glass, a small screen
    glow at the glass, a small flat light pool on the ground, and small flat rings around the glass only (0.14 S
    while carried, 0.115 S once it stands on the boulder).
- **"hoş görüyorlar" by bearing only (c).** All flowers are removed, both the burst and the per-step blooms.
  - Under the same load and slope he straightens: the lean drops by 0.11.
  - The neck compensates so his head comes level. It is level, never looking skyward.
  - His step lengthens slightly into a calm, even pace while the storm goes on.
- **Praise in every state (d).** The storm never parts.
  - From 50.6 to 51.5 it only calms a little: rain drops to 60 % and curtains to 65 %, and the wind and the flame lean
    are halved.
  - The banks keep drifting and the sky stays a stormy dusk. The upper-sky luminance is 0.259–0.263 from 49.5 to 54.0,
    with no brightening near 51.82.
  - Removed: dawn, sun, rays, the golden shaft, the gap glow and the dawn ground.
  - He bows to set the ibrik and the lantern on a knee-high boulder, lowers the bundle by its strap, and from 51.86
    raises both hands in du'a in profile. His head is a little bowed toward his hands, never up to the sky.
  - The three ridge saints (52.35/52.55/52.75) also stand in du'a, with their lanterns on the ground beside them.
- **Lower text band (e).** During 51.6–54.4 the man is framed with his head top at y 506–521 and his feet at ≈1150
  (camera z 1.78→1.84; the hip is held at screen (460, 826)).
  - The band 1180–1480 is the plain dark mountain face. Measured on post-processed frames: mean luminance **0.157**,
    SD ≈ 5.5/255.
  - What keeps it plain: no rocks are painted in the face below the summit; a dark flat wash is laid over the face and
    over the path-edge rocks left of the bundle (51.2–51.7); the rain is 88 % erased in 1170–1490.
- **Ending (f).** The radial cream bloom and the late light growth are removed. Over 54.2→54.6 there is a flat,
  uniform `globalAlpha` dissolve to `#F4EBD8`, held to 54.9.
- **Extra changes made under rules 2 and 3:**
  - Bundle: the bundle no longer falls onto his back from the sky. A load dropping from above literalises "a burden
    falls upon him" and could read as sent from the sky. It is now his travel bundle, on his back from the start. On
    "külfeti" the rain soaks it: the cloth darkens, it sinks and squash-settles, and he dips and leans under it.
  - Sigh: the gold "motes" after the sigh read as magic sparkles. Instead the wind tears the sigh-cloud into grey
    streaks that blow away with the rain.
  - Grumble: the pale jagged starburst read as a sparkle. It is now a dark tangled scrawl over a grey blot, an
    infographic symbol, which the gust tears into dark streaks.
  - Opening: the close-up is now z 5.2 on the lantern, with the hand on the ring. The distant world stays fully dark.
    The near world falls off smoothly from the lantern's glass as the flame catches (a radial darkness, so there are
    no ring edges on him), and the night lifts evenly over 42.95–44.05.

## Beat sheet (video seconds, v7)
| t | word | picture |
|---|---|---|
| ≤42.30 | – | uniform night |
| 42.38–42.62 | İşte 42.49 | close-up (z 5.2) on the lantern hanging from his fist. The flame catches (outBackSoft) and the lantern appears with it; everything else stays fully dark (veil 1.0) until the flame lights him; its light falls off smoothly over his hand, sleeve and trousers |
| 42.7–44.3 | bu sırra binaen | camera pulls back (lantern anchored) to the dusk establishing shot (no stars); the night lifts evenly 42.95–44.05 and reveals the six saints already walking up the switchbacks, each holding a small lantern out ahead (flame dot + faint glow) |
| 43.82–44.75 | ehl-i velayet 43.89 | he looks up the trail to the saints |
| 44.22 | – | first step; the lantern lags and swings with the start |
| 44.55–45.62 | hizmet 45.01 | copper ibrik paints in, he slows and pours on the dry sapling; the sapling perks and greens |
| 45.75–46.5 | meşakkat 45.71 | the slope rises with rock steps, camera tilts, lean follows the slope |
| 46.2–47.6 | musibet 46.67 | storm rolls in (three strata, curtains, rain); one soft lightning pulse at 46.9 (lantern flame gutters slightly) |
| 46.95–47.6 | külfeti 47.27 | the bundle on his back soaks dark, sinks and squash-settles; he dips and leans more |
| 47.95–48.6 | hoş görüyorlar | he straightens and lifts his head level, calm even pace; the storm goes on |
| 47.5–51.0 | – | three of the saints are still faintly seen up the ridge in the mist (dim figures with small lanterns) |
| 49.06–50.05 | nazlanmıyorlar | grey wisps gather into a sigh-cloud beside his head that never completes (60 %); the wind tears it into grey streaks |
| 50.13–51.05 | şekva etmiyorlar | a dark tangled scrawl (0.19 S) gathers beside him, ahead of and a little above his head; the gust (50.5–51.15) tears it into dark streaks |
| 49.9–51.1 | – | the neighbouring ridges emerge from the mist (darker than the mist) with the three ridge saints standing on them, lanterns on the ground behind them |
| 50.3–51.75 | – | camera pushes in to the summit framing (z 1.24 → 1.78) |
| 50.6–51.5 | – | the storm calms a little (rain to 60 %), stays stormy |
| 50.95 | – | walk ends on the summit (double support), closing step to 51.31 |
| 51.0–51.36 | – | he crouches (squat); the far hand sets the ibrik on the boulder ahead (51.30); the near hand sets the lantern on the ground just behind his heel (51.36) |
| 51.32–51.66 | – | far hand takes the strap and lets the bundle down onto the ground behind him (lands 51.63), lets go 51.66 |
| 51.50–51.84 | – | he rises; arms relaxed for a beat |
| 51.90–52.55 | Elhamdülillâhi 51.82 | du'a in profile: elbows fold first (hands rise close to the chest), then forearms 35–42° up, open palms up/toward the face, head slightly bowed. Held to 54.2 in the rain; the lantern stands behind his heel, nothing in front of his hands |
| 52.35/52.55/52.75 | – | the three ridge saints raise their hands into du'a (same pose and blend) (plural "diyorlar") |
| 54.20–54.60 | – | flat uniform dissolve to `#F4EBD8`; hold to 54.9 |

## Structure of the module
- **Ground**: `slopeAt` → 1 px table `ground(x)`. Gentle start, steep 0.6 from x 200–310 with rock noise (250–700),
  flat summit 800–1240, falls away to the right. Face-embedded rocks are skipped for 560 < x < 1500. Path-edge rocks
  are skipped for hipEnd − 0.5 S < x < SLAB.x1 + 40, where the lantern and the bundle are set down.
- **Summit**: `SLAB` holds four angular boulders (`SLAB.B`, shapes `BSHAPE`, painter `paintBoulder`). The big one
  (0.48 S wide, 0.36 S high, flat top) stands ahead of him at x0 = hipEnd + 0.26 S and takes the ibrik
  (`ibrikX` = x0 + 0.13 S). `lampX` = hipEnd − 0.10 S on the ground, `bundleX` = hipEnd − 0.33 S on the ground.
  `SLAB.topAt(x)` is the union top, used by `GROUND_CLIP` and prop placement.
- **Walk**: unchanged since v5 (speed track `VK`, step length scales with speed, phase table corrected so the walk
  ends in double support, `footAt` IK-plants the feet).
- **Man**:
  - Walk: `lanternHoldWrist` sets the wrist relative to the shoulder in world terms, plus a small gait give.
    `GRIP_A3`/`GRIP_ALONG` place the ring inside the fist. `gripOfHand`, `gripOnBase` and `lanternPt` convert between
    grip, base and the glass centre.
  - Summit constants: `T_SQ`, `SQ_IN/SQ_OUT`, `SQ_DROP`, `T_LAMP_DOWN`, `T_IBRIK_DOWN`, `T_STRAP`, `T_LOWER`, `T_REL`,
    `T_DUA`, `A3_DOWN`. `DUA_N`/`DUA_F` are the du'a arm angles; `duaSpec(from, to, u)` is the elbow-first blend.
  - The near-hand path to the lantern spot moves back first, then down, so the lantern's foot never passes through the
    ground or his feet. The squat depth is set so the hand reaches the spot exactly.
- **Light**: the man's lantern has its small `glow`, a ground pool (continuous in the glass height) and two clip-redraw
  passes on his figure (0.36/0.21 S, constant). Tiny lanterns use `tinyLight` (flame dot + faint glow, ≤ 0.08·size,
  alpha ≤ 0.35). There are no rings or discs anywhere. The opening night uses a uniform far-world veil (1.0 until the
  flame catches, then 0.95) plus a radial near-world falloff from the glass.
- **Layers** (parallax k): dusk sky 0.03, far range 0.1, massif + saints 0.25, hills 0.5, ground 1.0 (sprite at 1.2 px
  per world px). Storm strata, curtains and lightning are 0.06–0.12. The summit ridges (`mtn_sridges`) and the ridge
  saints are 0.3 against the summit camera `CAM_S`, and share the same emergence alpha.
- **Rain**: three tiles at half resolution in one scratch canvas, slanted by the wind. Only the text band is erased:
  65 % in 1275–1455 until 51.2, widening to 88 % in 1170–1490 by 51.6.
- `PROF` (export) has profiling marks and skip switches; it is off by default and has no effect on output. `DBG` gives
  tools read access (including `swingAt`, `fk`, `SLAB`, `SUMMIT`, `poseVariants`).
- Test timeline: `tests/mountain_tl.js` (DURATION 55; unchanged in v7).
  - `?dbg` overlays the integrator's lower text band (1180–1480) and the man's frame lines (480/1160) during 51.6–54.4,
    plus the earlier subtitle band, the current word and the gloss.
  - `?pose` draws the du'a pose sheet from `DBG.poseVariants`; variant 3 is the one in use.

## Measured (v7)
- Scene `draw()` only, headless Chromium + SwiftShader, every 0.2 s over 41.8–54.9: **median 68 ms, p90 105 ms,
  max 131 ms** (47.0, the lightning pulse).
- Determinism: 36 frames drawn forward, then in reverse order on the same page, every frame hashed: **0 differences**.
- Lower band 1180–1480 on post-processed frames, 51.6–54.15: mean luminance **0.152–0.153**, SD 5.4–6.1/255.
- Man framing at the summit: head top ≈ y 520, feet ≈ 1145–1150 (the `?dbg` lines are at 480 and 1160).
- Upper sky (y 0–500) luminance 49.0–54.0: **0.269–0.270**, flat (no brightening near 51.82).
- Lantern grip − placed spot at the set-down: 0.0 px from 51.33. The probe is
  `../work/rev_mountain/r2/probe.mjs geo|time|det`.
- `render.mjs --workers=1`: about 0.74–0.8 s per frame wall time.

## Where I could not follow a point literally, and why
- **Sigh "from the mouth"**: still not done. Anything leaving his mouth would say "he sighs", the opposite of
  *nazlanmıyorlar*. The wisps come from the storm.
- **Lantern "next to his rear foot"**: done, but he has to crouch to reach the ground. The rig's arm (0.32 S plus the
  grip) cannot reach a ring 0.21 S above the ground from a standing or bowing pose, so the set-down is a deep squat
  (hip drop 0.258 S).

## Known weaknesses / ideas
- The storm strata are stylised lobed bands, with lobes more regular than hand-painted clouds.
- The tiny saints read as figures with a small light at phone size; their limbs only read at full resolution.
- In the du'a rise the forearms pass through horizontal for about two frames (52.17–52.23), close to the body. This is
  the natural lifting arc, not a reach.
- During the walk the man is about 300–410 px tall, with a lot of dark ground below him. This was left as it was.
