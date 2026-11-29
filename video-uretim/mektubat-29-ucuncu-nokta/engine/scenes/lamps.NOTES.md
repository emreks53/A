# lamps.js (v9): "two lamps" (Bâki bir lambayı … mübadele etmek gibidir), t ∈ [35.3, 42.3]

## v9 changes (third revision to the client's rules: guide sections A, C2-8, C3)
API, time range and handoff colours are unchanged: flat `#F2D79A` for t < 35.64, the plain crossfade 35.64–35.95,
night `#161D2E` (+ faint dabs, mean 23.7/30.6/47.6) from 41.9. The module still draws no text.
- **The one-minute dial is gone completely** (ticks, hand, draining arc, circle; `drawDial`, `R_DIAL`, `bandPath`, `GLINT`).
  "One minute" is carried only by the candle itself:
  - it is now a **short thin stub** (wax half-width `CW` 15, height `WAX0` 58 → `WAX1` 10) on a **plain tin chamberstick**
    (shallow dish + short socket cup, sprite `lamps9_holder`, `paintHolder`, `HOLDER_PTS`; it replaces the clay saucer);
  - it melts down fast over 38.08 → 41.03 (`drainAt`: a short ramp-in, then a steady fast rate), with runs of wax down
    the sides and wax spilling onto the socket lip in the last 45 %;
  - the flame gutters in the last ~0.95 s (`gut`), keeps the "sönecek" waver, flares and goes out by scale at 41.11–41.24;
  - a **thin, nearly straight wisp** of smoke rises (3.6 → 1.6 px, tiny sway, no curls, no puffs), 41.18–42.08;
  - the room goes dark: its light fades with the flame (41.09–41.27), then the night sinks in (41.4–41.9).
- **The candle is lit from the first frame and never ignites on screen.** It no longer paints in at "bir dakika" or
  catches at 37.85. It stands on the shelf already burning, off-frame left in the opening; the opening camera moved
  right (x 548 → 690 / 684) so the **pull-out (36.8–37.45) reveals it**. Its light spills faintly into the left edge of
  the opening frames (an off-frame lamp), which is physically right. The wall sprite was widened (`BG.w` 1200 → 1320)
  for the new opening camera.
- **No halos, rings, pools with edges, bloom or glow.** Removed: the candle's 4 halo rings (`drawHalo`, `HALO_*`,
  `C_HALO`), the stepped elliptical pools with fringes (`ringPoly`, `zoneShape`, `FRINGE`, `K_ZONES`, `C_ZONES`, `K_AY`),
  and both `glow()` calls (lantern r 104, candle r 80). New light model (`drawLighting`):
  - each flame is a point light near the wall: E(r) = (1 + (r/d0)²)^-1.5 (lantern `K_D0` 175, candle `C_D0` 92,
    vertical × `WALL_AY` 0.9). I·E is mapped through three overlapping smoothstep bands (`L_BANDS`) onto the existing
    pre-lit copies of the wall (plum, rose, warm), each composited through a radial-gradient alpha mask (16 stops) in
    one scratch canvas `LM`. The result is a continuous falloff with no edge anywhere;
  - the **shelf top** under each light gets its own flatter falloff (horizontal surface, d0 = flame height above it);
  - nothing is lit below the shelf top; the ledge-lip bounce is three soft overlapping strips that fade along the lip;
  - **the lantern's solid cap shadows the wall above it** (`drawCapShadow`): 12 widening wedges from the cornice along
    the rays from the flame, alpha 0.062 each, summed and used to return the wall to its unlit copy. The penumbra is
    very wide, so the wall is simply dimmer above the cap; an earlier, narrower version read as two beams and was dropped;
  - `lightAt` (hand, sleeve, wax tint) uses the same E(r);
  - the lantern's light leaves smoothly with it as it is carried behind the drape (`kI`, 40.8–41.02).
- **Lantern (`paintLantern`, sprite `lamps9_lantern`): plain cap, clear glass.**
  - The dome's glowing drop-shaped piercings are gone: the cap is solid brass with five small **dark** round vents.
  - The two galleries' glowing pierced holes are gone: plain bands with six small dark round vents each.
  - The glass panes are **clear**: faint tint only (front 8 %, sides 18–24 %), one thin straight vertical reflection per
    pane, the wall (lit by the lantern) shows through. The panes no longer glow (the old bright `glass`/`glassHi` core
    could read as "the glass shining like a star", Nûr 24:35).
  - The oil font is a little fuller and stands visibly inside the glass; the flame sits on its wick stub as before.
  - It stands on the shelf (no niche), is carried by its ring (no hanging-lamp look), has no calligraphy or jewels.
- **Push-in ease (40.93–41.9):** the old ease `inOutSine(u^0.55)` started at full speed within one frame (a step in
  frame difference 2.0 → 5.4 at 40.97). Now `sin(πu/2)^1.5`: starts from rest, builds early, settles. z ≈ 1.21 at 41.15.
- **Kept:** the room, wall, shelf, drape, word timings, the far arm (two-bone, elbow) taking the lantern by its ring
  with the damped pendulum, the near hand carrying the candle along the shelf into the lantern's place (grip under the
  dish, `Cd.W2([-20, 2])`), the dashed ⇄ arrows (39.72–40.5), the push-in, the night.
- **v9 measurements:** raw frame at 41.9 mean 23.7/30.6/47.6 (unchanged handoff). Full frame incl. post ≈ 0.25–0.35 s
  in preview; render.mjs 1 worker ≈ 0.7–0.8 s/frame (as v8). Clip 39.8–42.0: no single-frame spikes after the push-in fix.
- **Backup of v8:** `work/rev3_backup/lamps.js`, `lamps.NOTES.md`. v9 previews: `work/rev3_prev/fin/`, sheet
  `work/rev3_prev/sheet_lamps.png`.


## v8 revision (kept where v9 above does not supersede it; compliance critic on v7: rule 1 / Divine-Name rule, halo reading, craft)
The client rules come before every artistic preference. The sentence is an explicit simile (teşbih), so the two
lamps stay as an illustrated comparison. What changed in v8:
- **Circular iris removed (P1a).** The gold flood no longer contracts as a disc of rings onto the lantern before
  "Bâki". In its place is a plain full-frame crossfade from flat `#F2D79A` to the finished scene, over
  `T.revA` 35.64 → `T.revB` 35.95 (inOutSine). It has no shape, no centre and no direction.
  - The lantern, its flame and its wall light are fully present and lit from the first revealed frame. Nothing
    emerges from the light.
  - The glow `revealA` ramp (36.1–36.4) is gone; the lantern's faint `glow()` is constant.
  - The opening camera is one slow drift, 35.64 → 36.8, z 1.39 → 1.355, eased with `E.outSine`, so it only
    decelerates. From 36.0 to the pull-out the only motion is that drift and the 1 px flame sway. Nothing happens
    at "Bâki" (36.19).
- **Niche removed (P1b).** The pointed-arch niche around a glass lamp reproduced the niche–lamp–glass image of the
  Nûr verse (24:35). I removed it, which goes against required change (d) ("keep a plain pointed arch"); the
  client's rule 1 overrides that.
  - Gone: the arch, the opening cut, the niche-interior parallax layer (`paintInterior`, 4 interior sprites, `camInt`),
    the stone frame, dotted border, gold line, Iznik tile band, and the warm level's clip to the opening.
  - The background is now a plain plum wall with the existing long wooden wall shelf and its brackets. A frieze band
    sits at the top and a wainscot below the shelf.
  - The lantern stands on the shelf right of centre: screen x ≈ 595 in the opening and ≈ 673 in the two-lamp shot.
    It is never centred in a frame.
- **Lantern halo rings removed (P2).** The four crisp concentric discs behind the glass (`K_HALO`, rose/amber/gold/cream)
  are gone. The lantern's light is carried by:
  - its lit glass panes;
  - a very faint, constant radial `glow()` (r 104, alpha 0.13);
  - the stepped wall pools. These are now **horizontal ellipses**: `K_ZONES` 338/252/194 horizontal radii,
    `K_AY` 0.66 vertical/horizontal. The light spreads sideways along the wall instead of forming a disc or nimbus.
    `ringPoly`, `zoneShape` and `lightAt` take the aspect ratio.
  - The candle keeps its small halo rings, which the critic accepted.
- **Arrows (P3):** they fade 40.30–40.50 (was 40.48–40.74) and are gone before the moving dial reaches the out-arrow.
  The closest approach of any arrow to the dial centre while visible is 148 world px, outside the amber arc (R+20).
- **Orange crescent (P3):** gone with the niche, because the warm level is no longer clipped.
- **Far arm (P4):** the far arm is now a two-bone arm (`armIK`): upper arm `L_UP` 330, forearm `L_FORE` 190, with a
  visible rounded elbow that bends upward so the forearm comes down onto the ring.
  - Sleeve: `elbowLine` (straight bones with a quadratic fillet, r 58) resampled by arc length. Three creases fan
    out from the inner elbow.
  - Shoulder anchor `A_FAR` (116, 372) is hidden behind the drape at the grip and travels with the carry. The old
    anchor was (−60, 200).
  - During the reach, the whole slightly bent arm swings in from behind the drape along a steeper line (+0.35 rad,
    length ×0.94 at the start). The hand angle follows the forearm (straight wrist) and equals the grip angle once
    on the ring, so the grip is unchanged.
  - The drape is a little fuller above the tie-back (`DRAPE_EDGE` top 264 instead of 252; 202 at y 285 instead of
    172; one extra fold), so more of the upper arm is hidden. It stays off-frame in the opening shot.
- **Lantern flame (P4):** lowered 5 px (`drawFlame` y = noz + 7) so it sits on the wick holder.
  - A short dark wick stub (3 px, `#3A2418`) rises into the flame base.
  - The oil font is one value step darker (mid brass, deep-brass left side, dark rim on the wick holder), so it reads
    through the glass.
- **Lantern light out (P4):** once the lantern is carried behind the drape, its pools step out warm → rose → plum over
  40.86–41.00 (`kza`), so no light pool lingers at the drape edge without a visible source. The drape's warm rim
  and the lantern glow follow.
- **Unchanged:** word timings, the lantern design (hexagonal brass and glass, pierced galleries, six-facet dome with
  drop holes, plain carrying ring), the lift by the ring with the damped pendulum, the carry path, the candle, the
  plain one-minute dial, the two-hand exchange with ⇄ arrows, the near arm, the smoke, the push-in, and the night by 41.9.
- **v8 measurements:**
  - Handoffs: raw frames at 35.600 and 35.633 are exactly `#F2D79A` (std 0). At 35.667 the mean is 237.6, 211.4,
    152.1 (crossfade start). From 41.9 the frame holds mean 23.7, 30.6, 47.6. The step from 41.867 to 41.9 is ≤ 0.23 levels.
  - Determinism: raw PNGs are byte-identical across two runs that rendered the frames in opposite orders (5 frames).
  - `draw()`: 11–28 ms average (best 10–24 ms); a full render with post is 31–55 ms.
  - Full clip `work/rev_lamps/v8_full.mp4` (35.3–42.3, 1 worker): frame-difference median 0.60, no single-frame spikes.
    The bells are the crossfade (peak 26), the pull-out (≈6) and the push-in (≈6.6).
- **Backups:** v7 is at `work/rev_lamps/lamps_v7_backup.js` / `.NOTES.md`, v6 at `lamps_v6_backup.*`. v8 previews are
  in `work/rev_lamps/final8/`.

## v7 revision (kept, except where v8 above supersedes it)
- The Aladdin-like kandil was replaced by the Ottoman brass-and-glass *fener* (sprite `lamps8_lantern`, `paintLantern`):
  - a hexagonal frame seen face-on, with glass panes lit from inside;
  - a small brass oil font with a wick;
  - two pierced brass galleries, a cornice, a six-facet domed cap with drop-shaped piercings (no crescents), a neck,
    a knob and a plain oval carrying ring.

  It is about 300 × 116 world px and stands at (585, 985), the spot where the candle later lands. The flame is
  steady (constant size, slow 1 px sway, slight lean when carried), and the light is perfectly steady with no swell
  on any word.
- Removed in v7: the eternity ring and its orbiting glint, the sparkles at "Bâki", the halo swell, the floating
  motes, the dial's completion ring pulse, the crescent finial, the spandrel rosettes and the shell fan.
- Sleeves are the man's cream shirt (`#F1E9D6` / `#D3C6AE` from rig.js), tinted by the scene light.
- The lantern is carried by its ring as a damped pendulum (`PEND`, ω0 5.2, ζ 0.32, ×0.2, peak ≈7°, a pure
  function of t). The carry path `KPATH` goes up first, then left above the candle. The out-arrow runs just below
  that path: (498,886) → (196,674).

(The sections below describe v6. Where they mention the kandil, the eternity ring, glints, motes, the alem,
spandrels, the niche, its interior layer, the iris, the lantern halo rings or the warm level's niche clip, the v7/v8
notes above supersede them.)

Module: `scenes/lamps.js` exports `init()` and `draw(ctx, t)`, where t is global video time. It also exports
`__dbg`, which holds pure-math hooks for the offline kinematics tool; the renderer does not use it.
Test timeline: `tests/lamps_tl.js` (DURATION 42.5). Set `MOCK = true` there to preview a fake gloss in the subtitle band.
The module draws no text. v5 is backed up at `work/lamps_tools/lamps_v5.js`.

## Handoffs (verified on the raw scene canvas)
- **t ≤ 35.633:** flat `#F2D79A` (mean 242,215,154, std 0). `draw()` returns early with a flat fill for t < 35.64.
- **Reveal (v8):** a plain full-frame crossfade. The finished scene is drawn, then flat `#F2D79A` is drawn over the
  whole frame at alpha `1 − inOutSine((t − 35.64)/0.31)`. The first visible change is at 35.667, after the
  integrator's 35.5–35.66 crossfade. The flood is fully gone at 35.95. Nothing contracts, gathers or emerges.
- **Night:** fades in over 41.4–41.9. From 41.9 the frame is screen-space `#161D2E` with very faint dabs
  (mean 23.7,30.6,47.6, std ≈4) and holds to 42.3 and beyond. The step from 41.867 to 41.9 is at most 0.3 levels.

## Layers, back to front (v8)
1. **Wall:** plain plum wall with the long wooden wall shelf (no niche, no arch).
   - Value bands: darker high wall above a frieze band, mid wall, darker low wall (wainscot) below the shelf with a
     quiet lozenge border. The subtitle band sits on the plain low wall.
   - Dabs: larger, sparser and darker away from the lamp area; finer and tighter near it.
   - Shelf: top face, front face, crisp flat under-shadow band, four brackets (x 336, 834, and two off-frame).
2. **Light:** 4 pre-lit copies of the wall (unlit indigo, plum, rose, warm). Each pool level is an **opaque** blit of
   the next copy, clipped to a wobbly ellipse with tangential dab fringes.
   - Lantern: horizontal ellipses, plum 338 / rose 252 / warm 194 world px horizontal radius, vertical × 0.66.
     The levels shrink 10 % at full carry speed.
   - Candle: circles 175 / 115 / 72.
   - All light is clipped above the shelf top (y 991). Below the shelf there is a crisp flat under-shadow band and a
     thin warm bounce line on the shelf lip.
   - Pools are centred 14 px below the flame. Overlapping pools are a union, with no lenses.
   - Lights out:
     - the candle's levels step out warm → rose → plum (gibidir +0.05 → +0.28);
     - the lantern's levels step out over 40.86–41.00, once it is behind the drape.
3. **Candle flame halo** (4 small flat rings: cream, gold, amber, rose at alpha 0.5) and the dial. The lantern has
   no halo rings.
4. **Arm back layers:**
   - near arm: a tapered Bézier sleeve plus the palm and fingers;
   - then the candle, the lantern (with a constant faint `glow()`) and its flame on the wick stub;
   - far arm: the whole arm over the lantern. It is a two-bone sleeve with an elbow, and the fist closes over the
     ring's top bar;
   - near arm front layer: the thumb over the saucer rim.
5. **Swap arrows** (annotation layer, on top), then the smoke.
6. **Foreground drape** at the top-left: its own parallax layer, k = 1.3. It slides in during the pull-out and frames
   the two-lamp shot.
   - The far arm emerges from behind it and the departing lantern disappears behind it.
   - It slides out during the push-in, is off-frame in the opening shot, and never enters y 1290–1440.

## Objects
- **Lantern (fener):** see the v7/v8 notes. It is about 300 × 116 world px, base (585, 985), sprite ×2.
  - Glass panes are lit from inside: a bright front pane with a flat core, side panes a step darker.
  - Oil font one value step darker than the glass. The flame sits on a dark wick stub.
- **Candle:** ×1.4 (wax 50 × 134 px, burns down to 70); clay saucer.
  - Tinted by local light: dark lavender before ignition and after death, warm when lit.
  - The flame glows through the top of the wax. The shade is on the side away from the lantern while the lantern is present.
- **Dial:** a plain timer. R 122, 60 ticks (12 bold, 48 faint). A hand sweeps clockwise and a thick amber
  remaining-time arc (12 px world) drains to 12 o'clock over 38.08 → 41.03.
  - On completion the hand only thickens and brightens briefly (no ring pulse).
- **Hands:** one person standing off-frame left, in rig.js skin and cream-shirt colours.
  - The sleeves are painted in 3 flat light steps, with a shade side, a warm rim on the side facing the flame and a
    cuff band.
  - Near arm: a tapered ribbon with a slight S-curve and two soft folds.
  - Far arm (v8): a two-bone arm (upper 330, forearm 190) with a rounded upward elbow and three creases at the
    inner elbow. The shoulder anchor is hidden behind the drape.
  - The hand opens on approach, follows a curved path and follows the forearm angle until it is on the ring.
  - The fist closes over 4–5 frames:
    - far hand: closes over the ring's top bar, with the ring hanging below it;
    - near hand: palm-up under the saucer, thumb on the rim;
    - on release, the near hand's fingers curl softly.

## Key times
| t | beat |
|---|---|
| 35.64–35.95 | (v8) plain full-frame crossfade from the flat flood to the finished scene; camera drifts z 1.39 → 1.355 (outSine) until 36.8 |
| 36.19 "Bâki" | nothing changes: lantern flame and light stay perfectly steady (only the ongoing slow drift and the 1 px flame sway) |
| 36.8–37.45 | pull-out to the two-lamp framing (z 1.16), settled before "bir dakika"; drape slides in |
| 37.53 "bir dakika" | candle paints in (dark, unlit); dial draws 37.68–38.13; ignites 37.85–38.23 |
| 38.08 → 41.03 | the minute: hand sweeps, amber arc drains, wax burns down |
| 38.85 "sönecek" | flame wavers ~0.9 s (leans, shrinks to ~50 %, light dips) |
| 39.0–39.6 | small reframe (z 1.17 → 1.12); camera locked 39.6–40.93 |
| 39.35–39.88 | far arm (with elbow) swings in from behind the drape; the fist closes over the ring bar 39.83–39.97 |
| 39.55–40.12 | near hand reaches in; holds the saucer 40.08–40.22 |
| 39.72–40.2 | ⇄ arrows draw: lantern out up and away to the upper left; candle in, a low arc along the ledge into its place. (v8) They fade 40.30–40.50 |
| 39.97 → | lantern lifted by its ring (damped pendulum swing ≤7°; smooth speed ramp 0.42 s to 1000 world px/s ≈ 37 screen px/frame); carried up-left behind the drape (from ≈40.85). (v8) Its wall pools step out warm → rose → plum over 40.86–41.00 |
| 40.3–40.93 | candle carried along a low arc into the lantern's place (inOutSine, peak 34 px/frame); 2 px landing settle |
| 40.91–41.05 | near hand lets go (fingers curl); withdraws to the left 40.96–41.24 |
| 41.03 "gibidir" | dial completes (the hand brightens briefly); flame flares 41.03–41.16, then shrinks by scale to an ember dot 41.19–41.65; smoke ribbon (11 → 4 px, two tones, curl, 3 puffs) 41.16–42.1; pools step out |
| 40.93–41.9 | push-in on the dying candle (z 1.12 → 1.6, smooth start that builds early: z ≈ 1.3 at 41.15) |
| 41.4–41.9 | scene sinks to night |

## Measured cost (v8; headless Chromium, software GL, load average ≈0.5)
- **`draw()`:** 10–24 ms best, 11–28 ms average per frame. Flood and night frames are ≈1 ms.
- **Full engine render** including the WebGL post: 31–55 ms.
- **`init()`:** 4 wall sprites (1560×2548), night (1080×1920), drape, lantern, saucer. The 4 interior sprites are
  gone (≈11 MB less). `init()` warm-up-draws 3 frames into a throwaway OffscreenCanvas.
- **render.mjs with 1 worker:** ≈0.74 s per frame wall clock, including readback and x264.
- **Determinism:** byte-identical PNGs for the same t across separate runs and in any frame order.
  There is no Math.random, Date or performance call in the module.
- **Frame difference** (v8_full.mp4, 270×480 grey): median 0.60, no single-frame spikes. Bells: crossfade (peak 26,
  an inherent full-frame reveal), pull-out ≈6, exchange ≈4, push-in ≈6.6.

## Critic points: what was done, and where I disagreed
(History of the v6 critic rounds; several of these elements are gone in v7/v8.)
- **Applied, art critic:** 1 (arms and hands), 2 (opaque stepped pools, flame-centred, niche-clipped warm level,
  shadow band instead of the below-shelf disc, step-out), 3 (ring vs. clock language), 4 (candle ×1.4, light-tinted,
  shade side), 5 (camera schedule), 6 (⇄ arrows on top, under-stroke, 10 px dashes, filled heads),
  7 (release before the flame-out, scale-kill and ember, ribbon smoke, warm spill at the corner), 8 (parallax),
  9 (kandil redesign), 10 (4-ring halo, flame contour), 11 (no onion-skin ghosts, earlier and gentler lift),
  12 (shadow clipped), 13 (wall variation, value bands, framing moved up ~60 px), 14 (iris), 15 (alem, spandrels, safe margin).
- **Applied, meaning critic:** 1 (speeds: kandil 37, candle 34 px/frame during the lock), 2, 3, 4 (thick ring plus
  an orbiting glint), 5 (ring carried), 6, 7, 8 (warm-up), 9 (ring bottom ≈1155 px), 10 (content moved up), 12.
- **Disagreement, arrow routing:** the meaning critic proposed two crossing arcs on open wall; the art critic
  proposed a clean ⇄ opposing pair. I used the ⇄ pair: one arc up and away from the lamp, one low arc along the
  ledge front. Both lie on open wall or the dark ledge, never under a hand, and their ends are more than 60 px
  apart. Crossing arcs read as one tangled path last time.
- **Disagreement, candle smear:** the meaning critic suggested a 2-ghost smear on the candle; the art critic asked
  for no onion-skin ghosts. I left it out: with the smooth inOutSine carry the peak is 34 px/frame, and it reads cleanly.
- **Disagreement, eternity-ring dots:** the meaning critic suggested 4 px dots; the art critic said dots read as
  clock ticks. I used no dots; the orbiting glint carries "forever".
- **Not done:** objects at parallax k 1.03 (art critic 8). It would make them slide on the ledge they stand on, so
  objects stay at k = 1 with the wall. Parallax comes from the drape (1.3); the v6 interior layer (0.88) was removed with the niche in v8.
- **Lamp's plum pool at the right edge (v6 history):** in v8 the lantern's plum ellipse reaches about x 931 in the
  two-lamp framing, just inside the right frame edge (935).
- **Note for the integrator (meaning critic 11):** the gloss 'değiştirmek' stays up until 41.97, over an almost black
  frame from ~41.75. Consider trimming its end to ≈41.6 in overlay.js. That file is not mine.

## Known weaknesses (v8)
- The far upper arm is still long between the drape edge and the elbow, about 290 world px, roughly 2.4 hand lengths.
  The lantern is about 430 px from the drape edge. The elbow and the hidden shoulder make it read as an arm, not a tube.
- At about 39.5 the far hand's fingertips first show as a small skin fleck at the drape edge.
- The lantern's wall light is still a set of nested (now horizontal, elliptical) stepped pools. They read as lamp
  light spreading along the wall, not as a disc behind the lamp.
- At the frame edge, the push-in raises its apparent speed to about 45 px/frame for 2–3 frames as it exits.
- In the two-lamp framing the lower ~40 % of the frame is plain dark low wall. This is deliberate: it is calm
  behind the subtitles and the player UI.

## Test commands (from engine/)
- `node preview.mjs ../work/rev_lamps/final8 35.8 36.19 38.5 40.0 40.45 40.9 41.15 42.0 --tl=./tests/lamps_tl.js`
- `node render.mjs ../work/rev_lamps/v8_full.mp4 --tl=./tests/lamps_tl.js --from=35.3 --to=42.3 --workers=1` (memory is tight: one Chromium at a time)
- `node ../work/rev_lamps/v8tools/arm.mjs` (far-arm shoulder/elbow/wrist geometry); `node ../work/rev_lamps/v8tools/arrow.mjs` (arrow-to-dial clearance during the fade)
- Tools in `work/lamps_tools/`:
  - `sheet.py`: video contact sheet (`BASE=35.3`).
  - `pngsheet.py`: PNG contact sheet.
  - `fdiff.py`: frame-difference and spike check.
  - `kin.mjs`: kandil and candle screen speed and visibility, via `__dbg`.
  - `timeit.mjs`: draw cost.
  - `contract.mjs`: raw handoff frames, first-frame cost, determinism.
