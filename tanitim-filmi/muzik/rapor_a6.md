# Kenz film music -- A6: four new layers on top of A5g

**Nobody has listened to this.** The composer (Claude) cannot hear, and nobody on the production side can either. Everything
below was written by construction and verified only by measurement. Words such as "audible", "brighter" or "payoff" are
inferences from numbers. Only a listener can confirm them.

| take | file | md5 | script |
|---|---|---|---|
| A6  | `a6/muzik.wav`  | `08d27b7f3bdd47a45d3a34113a3a8caf` | `bestele_a6.py` (+ `a6_katmanlar.py`) |
| A5g (base, unchanged) | `a4g/muzik.wav` | `92c288efbaf08c985f3e328a363a536e` | `bestele_a4g.py` |

The client's request, verbatim: "Eski sürümde 4 yeni alt nota ekle. Çok uyumlu ve harika şekilde ekle. Müzik inanılmaz lezzet
verici gaza getirici ve çığır açıcı olsun. Yeni 4 alt nota da da video değişim anlarına uyumlu ve hepsi birbirine uyumlu
kurgulansın." Their clarification: "Katman katman olsun ama hepsi bas sesi olmak zorunda değil."

This was read as follows:
- Keep A5g and the film exactly as they are.
- Add four new layers that enter one after another on the section turns.
- Every new note sits on a picture cut, or on the 16th grid that leads into a cut.
- The layers must agree harmonically with A5g and with each other.
- The layers are not all bass.

The standing constraints still hold:
- No organ, no choir, no drum kit, no jazz, rock or metal idiom.
- The approved ending from 56.25 s on must not be degraded. From 57.5 s on, the file must stay identical to A5g apart from the
  master gain.
- Integrated loudness -16 LUFS, true peak no higher than -1.5 dBFS.
- Left and right balanced.

## How it is built

`bestele_a6.py` builds A5g's pre-master mix with `bestele_a4g.py`'s own `icra()` and `miks()`. That mix, through A5g's master,
reproduces A5g byte for byte (`--a5g-denetle` checks this). The script then adds the four layers from `a6_katmanlar.py`, sends
each to A5g's hall reverb, and runs the sum through A5g's own master: the same filters, the same L/R balancing, the same
-16 LUFS target and the same limiter. Because the master normalises integrated loudness, the old music now sits 0.67 dB lower
in the file.

| layer | enters | instrument | what it plays |
|---|---|---|---|
| K1 sparkle | 12.5 s (bar 6) | celesta (FluidR3 0:8, hammer attack, high frequencies tamed by a shelf); glockenspiel (GU 0:9) an octave up from bar 14 | One note on every cut. The notes trace the logo's signature motif, root-5th-9th-3rd (the logo plays E4 B4 F#5 G#5 at 65 s), transposed to each bar's chord. In bars 8 and 16 the last note is the 4th, matching the theme's suspended E. Bar 23 is a rising "rocket", E4 B4 E5 \| F#5 B5 D#6, whose leading tone resolves to the arrival's E. |
| K2 timpani | 22.5 s (bar 10) | tuned timpani (GU 0:47), each note pitch-corrected | It enters with a crescendo roll on B2 from 21.25 s, landing on the C#3 downbeat at 22.5 s. Hits on bar downbeats, then beats 1 and 3 from bar 14, then every cut from bar 18. 16th-note pickups lead into 32.5 s and 42.5 s. When the bass plays a passing note, the timpani follows it. The timpani is damped at chord and bass changes, and the 1.5x partial of the fifth notes is notched. |
| K3 ostinato | 32.5 s (bar 14) | spiccato-style strings: slices of GU 0:48 with a synthesised bow "bite" | 16ths on the high-string pedal (B4 / C#5), with the upper octave accented on each cut. Notes that would form a second with the theme or with a ringing K1 note move to the nearest chord tone. |
| K4 brass | 42.5 s (bar 18) | trombone (GU 0:57) and horn (GU 0:60) in open fifths | Marcato hits on bar downbeats and on cuts where the on-screen text changes. One swell leads into 42.5 s; another peaks on the last cut before the arrival (56.875 s). |

Rules that apply to every layer:
- Each new note is polarity-aligned with whatever already sounds at its pitch. In 376 placements, none cancelled what was
  sounding (worst +0.00 dB).
- A breath before the arrival: from 56.92 s to 57.30 s all layers fade to -8 dB, and they close at 57.42 s (60 ms).
- In bars 18-23 an arrival-margin curve dips the layers wherever the climax would get louder than the arrival. The dip is at
  most 4.5 dB, smoothed over 0.6 s, with slopes of at most about 12 dB/s. Bar averages are -0.2, -0.2, -0.4, -1.5, -1.6 and
  -2.3 dB.

## Review

The design was checked twice, by measurement, by independent reviewers. Each first-round finding was re-measured by a second,
sceptical reviewer.

First round: four lenses (harmony, rhythm and cut sync, mix, orchestration and intent). Adopted:
- Timpani clashes with the bass: ringing over chord changes, bass passing notes, and B2 against G#2 in bar 20.
- K1/K3 major seconds on beat 2.
- K1's D#6 against the theme's suspended E in bars 8 and 16.
- The bar-23 rocket, which overshot the climactic E6 and flammed by 21 ms against A5g's motor on the two off-grid cuts.
- The timpani layer limiter, which erased the downbeat accents.
- The arrival losing its jump (in d1, the climax was 1.06 LU louder than the arrival).
- No EQ in the 2-6 kHz band.
- The GU celesta being a pure sine.
- The string slices having no bow attack.
- The timpani 1.5x partial.

Rejected, because measurement did not support them or their side effects outweighed the gain: brass re-voicing, a brass
marcato re-attack, motto glockenspiel pings in bars 6-13, a common onset offset, a master-aware pre-limiter, whole-bar
3-6 dB caps.

Second round: regression and intent audits of the merged design. Adopted:
- Re-smoothing the arrival curve after its cap.
- A -10 dB shelf at 4 kHz on the FluidR3 celesta, which was about 10 dB brighter than the GU celesta above 4 kHz.
- The timpani entry was almost inaudible: +0.18 dB in 50-250 Hz at the 22.5 s hit. The crescendo roll, the louder entry hit
  and the louder bars 9-17 fix this: in bars 10-13 the median best-band level against the old music rose from -4.7 to
  +0.3 dB.

## Measurements of the delivered file (`a6/muzik.wav`)

| measure | A6 | A5g |
|---|---|---|
| integrated loudness | -16.00 LUFS | -16.00 LUFS |
| true peak | -1.92 dBFS | -1.98 dBFS |
| master limiter, most / share of samples > 0.1 dB | -2.57 dB / 0.99 % | -1.78 dB / 0.52 % |
| loudest climax moment (400 ms, bars 18-23) minus arrival peak | +0.39 LU | -0.62 LU |
| step into the arrival (57.0-57.4 -> 57.5-57.9 s) | +1.06 LU | +1.26 LU |
| 57.5-60 s vs A5g x gain: difference / signal, correlation | -39.5 dB, 0.99995 | -- |
| 60-71.5 s vs A5g x gain | -52.8 dB, 1.00000 | -- |
| L/R difference from A5g, per bar | within 0.04 dB | -- |

Limiter per bar, most reduction in dB (A5g -> A6): bar 19 0.0 -> -2.0, bar 20 -0.7 -> -1.7, bar 21 -1.3 -> -1.2,
bar 22 -1.8 -> -2.6, bar 23 -1.6 -> -2.3, bar 24 (arrival) -0.9 -> -0.3. It is 0.0 in bars 1-15, as before.

Cut sync (perceived onset = half of the local envelope rise, compared with the note time):
- K1: median +0.1 ms, latest +10 ms.
- K2: median +0.3 ms.
- K3: median +3.1 ms.
- K4: median +7.1 ms; the brass samples swell slowly, spread -28 to +37 ms.

The rocket's two grid hits (55.9375 / 56.5625 s) sit 20.8 ms from the picture cuts, which is half a frame. There, K1, K2 and
K3 land within 3.1 ms of each other and of A5g's motor.

Harmony audit:
- No same-octave second with the theme in any layer.
- No second between new layers.
- Notes outside the chord appear only where intended: the sus4 E6 at 19.375 / 39.375 s, and the timpani B2 doubling the bass's
  passing 7th at 44.375 / 44.844 s.

Pitch:
- K1: at most 2.9 cents.
- K4: at most 11.9 cents.
- K3: 2 of 159 notes read more than 15 cents off, at most 28.8; one of these is a low-confidence reading.
- K2: each note is pitch-corrected in isolation, by at most 10 cents. The in-mix readings above 15 cents are artefacts of the
  analysis window: neighbouring roll and pickup notes spill into it.

Level of each layer against the old music, median over 250 ms note windows (dB):

| | 12.5-22.5 | 22.5-32.5 | 32.5-42.5 | 42.5-50 | 50-57.4 |
|---|---|---|---|---|---|
| K1 | -11.8 | -12.7 | -12.1 | -11.2 | -13.8 |
| K2 | -11.6 (roll) | -13.5 | -13.2 | -12.3 | -15.3 |
| K3 | | | -15.8 | -12.6 | -14.4 |
| K4 | | | | -9.1 | -11.1 |

## Known weaknesses

- **Climax against the arrival.** The climax is still up to 0.39 LU louder, in 400 ms windows, than the arrival's peak. In A5g
  the arrival is 0.62 LU above the climax. Removing this completely would mean 3-6 dB whole-bar cuts in bars 21-23, which the
  review measured as too costly. The step into the arrival (+1.06 LU, after the breath) and the brightness step (+3.5 dB in
  2-8 kHz, as in A5g) are kept.
- **Brass masking.** In the climax the brass is largely masked: its partial loudness against everything else is about 5 %. It
  adds colour and weight more than a separately audible line. Each extra dB would cost about 0.1 LU of arrival margin.
- **Limiter.** The master limiter works harder than in A5g (-2.57 dB against -1.78 dB, on transients of about 12 ms), mainly at
  the climax downbeats, where polarity-aligned accents add onto A5g's own beat.
- **Synthesised articulation.** The string ostinato is cut from a sustained patch, and its bow attack is synthesised. The brass
  hits keep their samples' slow swell.
- **Nobody has listened.** A listener has to make the final decision. A5g and the film cut with it remain unchanged. The A6
  film is a separate file: the same picture stream, with only the soundtrack replaced.
