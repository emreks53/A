# Kenz film music -- A5 / A5g: a new ENDING (56.25 - 71.5 s) on top of A4 / A4g

**Nobody has listened to this.** The composer (Claude) cannot hear, and nobody on the production side can either. Everything
below was written by construction and verified only by measurement. Words such as "warmer", "fuller", "more beautiful" are
inferences from numbers; only a listener can confirm them. Where a measurement does not support a claim, it is said so
(section 5).

| take | file | md5 | script | base |
|---|---|---|---|---|
| A5  | `A5/muzik.wav`  | `2c709ea9beb3891c231434fd7bf3dc26` (after the repair; before it: `33f426b6...`) | `bestele.py` (`python3 bestele.py --cikti A5`) | A4, `ref/A4.wav` `bda99725b40c3ea35203d3045b3f0549` |
| A5g | `A5g/muzik.wav` | `92c288efbaf08c985f3e328a363a536e` (after the repair; before it: `53f6d1db...`) | `bestele_a4g.py` (`python3 bestele_a4g.py --cikti A5g`) | A4g, `ref/A4g.wav` `83317b6795c98df478829379ddff382b` |

Client request (verbatim): "görseller bittiğinde açık renk arka plana geçiş anındaki ses efekti ve harflerin çıkarken ki ses
efektleri daha güzel olsun. Motivasyon ve epik karışımı". Read as: the transition at 57.5 s, the sounds on the three words
(60.0 / 61.25 / 62.5), the logo mark (64.0), the four letters (65.0 / 65.625 / 66.25 / 66.875) and the final chord (67.5)
must become one piece of MUSIC, clearly fuller, "motivation + epic". The montage before 56.25 s must not change.

Paths below are relative to this directory. Logs of every number: `_is/olc_A5_son.log`, `_is/olc_A5g_son.log` (final
self-check of the two delivered files against their bases), `_is/olc_A4_once.log` (A4 before), `_is/onizleme_NN*.log`
(17 working rounds), `_is/zarf_adim.log`, `_is/ilk_ornek.log`.


## Onarım (repair after the independent measurement) -- the CURRENT state of both delivered files

The first A5 / A5g (md5 `33f426b6...` / `53f6d1db...`, kept in `onarim_oncesi/`) were measured independently
(`olcum_1/olcum_raporu.md`): verdict **fail** on G5 (beating at letters 3 and 4 worse than the base) plus four should-fix
findings. This section lists every defect with its measured cause, the change, and the measurement after it. **Sections 1 - 5
below are the composer's text and numbers from before the repair; where a number changed, the value in this section is the
current one.** Nobody listened to the repair either: every statement here is a measurement.

Every defect was first reproduced with my own tools (`_is/onarim/`); the measurer's metric B was copied unchanged
(`_is/onarim/vuru.py`) and returns the measurer's numbers for the old files and the bases to two decimals. The ending code is
still line for line the same in both takes; the ending's numbers below are identical in A5 and A5g unless both are given.

### What was wrong in principle, and the principle of the repair

All four cancellation findings had one cause: **two layers played the same pitch without a defined phase and frequency
relation.** The string-ensemble sample wanders in phase by itself; the pure pads started in a random phase (the letters' harmony pads
had three detuned oscillators); the horn samples entered with whatever phase the sample had. Against a plucked note of the same pitch that is already ringing
they drift into opposition and take the partial away. Repair, applied the same way everywhere:

1. the plucked / struck sound is placed first; every sustained layer is fitted to it;
2. pure pads are synthesised partial by partial in the **measured phase and frequency** of what already sounds at that pitch
   in the reference channels, including the phase of the channel EQ (`ped_es`); a pad therefore adds to the ringing note for
   its whole length (frequency following limited to max(1.5 Hz, 0.15 %); for the long final chord refined over a 1.2 s window);
3. sustained horn samples are aligned by a sub-period delay and polarity to the same reference (`korno_es` / `yay_es`);
4. the string-ensemble sample no longer carries a line on a pitch that a plucked sound also plays (it stays as colour only:
   7 dB under the pure pad on the words' top voice and on the final chord's B5; in the bloom 1 - 4 dB under the pads and 5 - 8 dB
   under the horns);
5. pan by PITCH: all layers of one pitch sit on the same side (in-phase layers on opposite sides cancel in the side channel,
   which is why the final chord and the first two words were narrow).

### Defects: cause, change, measurement after

Notch depth = deviation of the partial from the straight dB line between the window edges, L / R / mono (`lab.py iz`, the
measurer's view); "before" = the first A5, "base" = A4. Log: `_is/onarim/t10_kusur.log`.

| # | defect (measurer) | cause (measured) | change | after (before; base) |
|---|---|---|---|---|
| M1 | letter 3: motif F#5 (740 Hz) cancelled 66.55 - 66.95 s | the string line played the same F#5; its phase against the decaying motif went to 137 - 180 deg | the line on F#5 / G#5 is a pure pad in the motif's phase and frequency (`LOGO_CIZGI_PED`); horn line aligned to the motif | 740 Hz: **-2.9 / -0.4 / -1.6 dB** (-18.3 / -15.4 / -38.2; base -0.5 / -1.0 / -0.3) |
| M1 | same note, octave partial 1480 Hz | the string line's octave partial, random phase; found during the repair: the 6th partial of the harmony's B3 lies at 1481.6 Hz, 1.6 Hz from it, and beat it down at the letter change | pad partials follow the measured frequency of the ringing partial (limit max(1.5 Hz, 0.15 %)) | 1480 Hz: **-5.7 / -3.6 / -4.4 dB** (-30.0 / -16.3 / -27.0; base -2.8 / -2.0 / -2.3) |
| M1 | letter 4: B4 (494 Hz) -40 dB for 0.39 s | 2nd partial of the harmony pad's B3 against the ringing B4 of letter 2, random phase | harmony pads: one oscillator, every partial in the phase and frequency of what rings in `logo` / `logo_yay` | 494 Hz: **-4.2 / -1.9 / -3.2 dB** (-31.7 / -23.0 / -31.0; base -1.4 / -2.3 / -1.8) |
| S2 | mark: C#5 (554 Hz) -21 / -30 dB | string C#5 against the harp figure's C#5 | C#5 / E5 of the swell are pure pads in the phase of the harp note that plays that pitch in the figure; horns aligned to the figure | C#5: **-0.8 / -0.7 / -0.7 dB** (-30.1 / -21.2 / -29.7); E5 -0.4 / -0.2 / -0.3 (0.0 / -9.2 / 0.0) |
| S3 | arrival bloom: E5 3 - 14 dB weaker than the base 58.0 - 59.7 s; bloom only +0.77 LU over 58.5 - 60 s | bloom horns / pads entered in random phase against the tutti's held E5 / G#5 and took them away | bloom horns and pads aligned to the tutti (`VARIS_T`), measured 0.9 - 1.7 s after the hit; pure pads on E5 G#5 B5 (was E5 only), strings 4 dB lower; the swell peaks 1.7 s after the hit (was 0.9 s) so that it fills 58.5 - 60 s instead of adding to the hit | E5 never below the base: 58.6 s -17.8 dBFS (-26.7; base -19.1), 59.2 s -21.1 (-43.0; base -29.1); notch -0.7 / -1.5 / -0.1 dB (-38.1 / -12.6 / -35.1). Mean loudness 58.5 - 60 s **-14.38 LUFS = base +1.95 LU** (+0.77) |
| S4 | bed before word 1 only -30.2 LUFS; fall of 16.1 LU in 0.75 s | the bloom's curve was down to -10 dB at 59.65 s and -18 dB at 60.0 s | bloom curve holds -6 dB at 60.0 s and releases in 0.30 s under word 1; the bed's ninth F#5 enters in the phase of the cascade's ringing F#5 | last 400 ms before word 1 **-25.65 LUFS** (-30.22; base -33.32); 59.0 -> 59.75 s falls 13.3 LU (16.1; base 18.4); largest fall per 100 ms -2.52 LU (-3.02) |
| S5 | final chord 4.7 dB narrower than the base | layers of one pitch sat on opposite sides in phase: no side signal | pan by pitch (`SON_PAN`, `SON_GENISLIK` 0.53); low horns E3 / B3 cut at 1.5 x fundamental (their upper partials drifted against the pads) | side / mid **-10.4 dB** (-15.3; base -10.6); E4 notch -3.3 / -2.1 / -2.5 dB (-9.7 / -11.9 / -12.3), B4 -0.3 / -0.8 / -0.5 (-6.9 / -6.5 / -6.9) |
| S5 | words 1 and 2 narrower than the base (-13.1 vs -10.1; -16.1 vs -8.0) | same | pan by pitch per word (`SOZ[..]['pan']`, `SOZ_GENISLIK` 0.50 / 0.78 / 0.42), each pitch opposite to the side on which the reverb answers it | word 1 **-9.7 dB** (base -10.1): fixed. Word 2 **-10.5 dB** (-16.1; base -8.0): 5.6 dB wider than before, still 2.5 dB narrower than the base (see weak points) |

Notes of the measurer:

- **D#5 under E5 at letter 4** (was within 10 dB for about 0.2 s): the V chord's D#5 releases before the next letter
  (`LOGO_KISA_EGRI`); at 66.92 s (45 ms after the cue) D#5 is at -60.8 dBFS, 23 dB under E5 (before: -33.3 dBFS until 67.0 s).
- **Bass overlap at the word changes** (about 150 ms): bass release 0.24 s; at 61.30 s A2 is 10.5 dB under B2; at 62.55 s B2 is
  9 dB under C#3 and at -63 dBFS by 62.60 s (before: -42.5 dBFS).
- **Letters in mono**: mono-sum loss of the letters -0.09 dB (-0.20; base -0.05).
- **Roughness** (estimator P, whole ending): 0.0384 = x1.20 of the base (before 0.0404 = x1.26; climax 0.056).
- **Bass-drum roll of the lead-in (band around 85 Hz)**: not changed. It is an unpitched drum 8 - 12 dB under the bass in the
  only second where the montage still plays; retuning or lowering it moves the bar that feeds the master's balance curve of
  the montage (G2) for a finding the measurer only noted.
- **Second letter's samples 3 ms early**: unchanged (declared by the composer; the note opens late).

### Constants of the ending that changed (first A5 -> repaired), complete list

Levels were re-trimmed because layers that now add in phase are louder than layers that partly cancelled; the targets were the
composer's own level arc and the montage gain (G2).

| constant | before | after |
|---|---|---|
| `CICEK_EGRI` (bloom curve, s after the hit: dB) | 0.9: 0, 1.8: -5.5, 2.15: -10, 2.5: -18 | 1.0: -15, 1.5: -3.5, 1.7: 0, 2.0: -2.6, 2.5: -6 (short curve for G#: 1.7: 0, 2.15: -13); release 0.30 s |
| `CICEK` / `CICEK_DB` | horns 0 / -2.5 / -2, strings -5 / -4 / -6, pad E5 -4 | horns -1 / -3.5 / -3, strings -9 / -8 / -10, pads E5 G#5 B5 -5 / -6 / -9 |
| `YATAK_DOKUZ_DB` (bed ninth), entry | -9, enters 1.45 s after the hit | -8, enters 1.85 s after the hit |
| `SOZ[..]['pan']`, `SOZ_GENISLIK` | 0.12 / 0.26 / 0.42, pan by layer | 0.50 / 0.78 / 0.42, pan by pitch |
| `SOZ_DB` | 0 / 2.6 / 4.4 | -1.0 / 1.6 / 3.4 |
| `SOZ_YAYLI_DB` (string colour of the top voice) | -5 | -10 |
| `SOZ_EGRI`, `SOZ_EGRI_SON`, `SOZ_BAS_EGRI` | 0.38: 0, 0.75: -3.5, 1.2: -13 (bass 0.8: -3, 1.2: -10) | rounded: 0.6: -1, 0.8: -2.8, 1.0: -6.5, 1.2: -13 (bass 0.8: -2, 1.0: -5, 1.14: -10; release 0.24 s) |
| `ISARET` top voices, `ISARET_DB` | strings C#5 E5 at -1 / -2 | pure pads C#5 E5 at -4.5 / -5.5 |
| `LOGO_YAYLI` -> `LOGO_CIZGI_PED` (+ `_DB` -7.5) | string line F#5, G#5 at `LOGO_DB` - 4 | pure pad F#5, G#5 at `LOGO_DB` - 7.5 |
| `LOGO_ARMONI_DB` | three detuned oscillators, -5 | one oscillator, -1 (same power) |
| `LOGO_DB` / `LOGO_MOTIF_DB` | -1.4 / 1.2 / 5.3 / 4.8 ; -7.3 / -4.1 / -2.6 / -0.4 | -2.0 / 0.6 / 4.2 / 4.2 ; -7.9 / -4.7 / -3.2 / -1.0 |
| `LOGO_CIZGI_EGRI`, `LOGO_KISA_EGRI` | 0: -4, 0.22: 0, 0.625: -3 (corner) | rounded, peak at 0.32 s; short curve for the V chord's D#5 (ends 0.50 s) |
| `SON_AKOR_DB` | 7.1 | 5.4 |
| `SON_PAN`, `SON_GENISLIK` | pan by layer, at most 0.3 | pan by pitch, 0.53 |
| `SON_YAYLI_DB` (B5 string colour) | -11 | -14 |
| `SON_KORNO_KES_PES` | horn cut 2.6 x fundamental | E3 / B3: 1.5 x fundamental |
| `DENGE_SON['varis_cicek']` | -0.21 dB | +0.62 dB (balance bar 24 back at the base's value: ln R/L -0.0622) |

### Slow beating (the measurer's metric B, the fail criterion)

Energy-weighted level ripple of the sustained partials, dB rms; in brackets the worst partial within 15 dB of the strongest
(rms / peak-to-peak). `_is/onarim/vuru.py`, same numbers for A5 and A5g.

| hold | after | before | base |
|---|---|---|---|
| tutti 57.75 - 58.85 | 1.50 (6.55 / 33.7) | 1.60 (6.56 / 34.1) | 1.31 (6.54 / 33.9) |
| bed 59.05 - 59.95 | 1.01 (2.68 / 15.1) | 1.14 (4.08 / 34.3) | 1.14 (3.63 / 20.7) |
| word 1 | 0.64 (1.23 / 10.2) | 0.70 (1.42 / 7.9) | 0.76 (0.80 / 3.5) |
| word 2 | 0.43 (1.04 / 4.4) | 0.58 (2.26 / 9.3) | 1.32 (3.20 / 13.6) |
| word 3 | 1.16 (1.93 / 11.2) | 1.39 (1.62 / 11.3) | 0.69 (1.54 / 8.3) |
| mark 64.25 - 64.97 | 0.98 (1.47 / 6.6) | 1.27 (6.54 / 37.6) | silent |
| letter 1 | 0.45 (0.82 / 6.9) | 0.39 (0.99 / 6.1) | 0.50 (2.04 / 8.6) |
| letter 2 | 0.44 (1.21 / 5.5) | 0.45 (1.18 / 7.6) | 0.36 (2.06 / 10.5) |
| **letter 3** | **0.29 (0.37 / 2.0)** | 1.21 (5.65 / 40.6) | 0.21 (1.12 / 4.8) |
| **letter 4** | **0.31 (0.65 / 2.8)** | 0.58 (2.95 / 15.0) | 0.15 (0.44 / 2.2) |
| final 67.9 - 69.0 | 0.30 (1.09 / 5.0) | 0.47 (1.96 / 9.0) | 0.78 (3.19 / 18.1) |
| final 69.0 - 70.4 | 0.56 (1.39 / 6.7) | 0.61 (1.81 / 9.3) | 0.71 (1.27 / 6.5) |

Letters 3 and 4 are now the two calmest holds of the ending and lie inside the range of the base's own letters (0.15 - 0.50),
but **they are still 0.08 / 0.16 dB rms above the base's value for the same letter** (see weak points for what the remainder
is). During the repair a new cancellation appeared and was removed before delivery: the final chord's G#5 pad ran 0.26 Hz
above the ringing G#5 of letter 4 and took it away in the tail (mono -52.7 dBFS at 69.4 s against -36.2 before the repair);
with the frequency refined over a long window the tail is -36.9 dBFS at 69.4 s and decays evenly (-33.2 / -36.9 / -47.8 /
-55.0 dBFS at 69.0 / 69.4 / 69.8 / 70.2 s).

### Guard rails of the delivered files

| | A5 (before; A4) | A5g (before; A4g) |
|---|---|---|
| G2 one constant gain of the montage | **+0.0010 dB** (-0.0087) | **+0.0044 dB** (-0.0056) |
| G2 residual, whole span | -92.6 dB re signal (-79.8) | -83.4 dB (-81.4) |
| G2 worst 100 ms / worst 10 ms window | -80.5 / -75.9 dB (-64.3 / -60.2) | -69.9 / -65.1 dB (-67.8 / --) |
| G2 balance curve, bars 22 / 23 | +0.0006 / +0.0012 dB | -0.0008 / -0.0018 dB |
| G3 format | 48 kHz, 24 bit, 2 ch, 3 480 000 frames; zero from 71.5 s | same |
| G3 loudness / true peak / sample peak | -16.000 LUFS / -1.980 / -2.000 dBFS | -16.000 LUFS / -1.976 / -2.000 dBFS |
| G3 limiter, largest reduction | 1.35 dB at 47.547 s, montage (A4 1.35) | 1.78 dB at 54.397 s, montage (A4g 1.77) |
| G3 limiter in the ending | lead-in 0.97, arrival 0.93 (A4 0.97), 0 after 60 s | lead-in 1.59, arrival 0.91, 0 after 60 s |
| G3 DC | L -2.8e-6, R -2.9e-6 | L -3.4e-6, R -3.4e-6 |
| G3 mono, whole file: L/R correlation / mono-sum change | 0.8266 / -0.394 dB (A4 0.8225 / -0.404) | 0.8428 / -0.355 dB (A4g 0.8397 / -0.363) |
| G6 md5, three renders each (the second from an EMPTY note cache) | `2c709ea9beb3891c231434fd7bf3dc26` every time | `92c288efbaf08c985f3e328a363a536e` every time |

- **G1**: `diff(bestele.py, bestele_a4g.py)` is the same 146 lines as before the repair (apart from the md5 / header lines);
  the ending was spliced into both scripts from the same two files (`_is/bitis_sabit.txt`, `_is/bitis_icra.txt`).
- **G2, how it was held**: the montage's samples are untouched; its gain follows the gated integrated loudness of the whole
  file. After the other repairs the gain stood at -0.017 dB (worst 100 ms window -58.6 dB, because the limiter is not linear).
  It was brought back by letting the words' sustained layers hold 1 - 2 dB longer on a rounded curve (`SOZ_EGRI`,
  `SOZ_EGRI_SON`, `SOZ_BAS_EGRI`): three 400 ms blocks cross the loudness gate (`_is/onarim/kazanc.py`). A louder mark did the
  same but moved the onset measure of letter 1 to +4.5 ms and was rejected; the mark keeps the composer's level and shape.
- **G4** onset lag, ms after the cue (measurer's method), after | before | base: 57.5 +4.88 | +4.88 | +4.85 (A5g +4.81 | +4.81 |
  +4.79); 60.0 +1.60 | +1.60 | +2.92; 61.25 +1.19 | +1.21 | +3.02; 62.5 +1.15 | +1.15 | +1.04; 65.0 +1.65 | +1.71 | (base rises
  from silence); 65.625 +2.35 | +1.38 | +3.58; 66.25 +1.73 | +1.08 | +2.54; **66.875 +1.94 | +1.77 | +1.77**; 67.5 +4.94 | +5.56
  | +10.81. No onset sample was moved by the repair. Letter 4 reads 0.17 ms later than the base because the level just before
  the cue is higher now (the F#5 that used to be cancelled there sounds): the first crossing of pre-level + 6 dB is at +1.46 ms
  (base +2.25).
- **Level arc** (momentary LUFS after the cue), A5: arrival -9.97 at 57.75 s (A4 -9.98 at 57.75 s; before the repair -9.81 at
  58.04 s, i.e. the bloom no longer exceeds the hit) | words -22.29 / -20.52 / -19.63 | mark -29.9 rising to -26.3 | letters
  -18.75 / -18.44 / -16.81 / -16.44 | final chord **-14.75 = 4.8 LU under the arrival**, 1.7 LU above letter 4. A5g: -10.00 |
  -22.33 / -20.56 / -19.67 | letters -18.79 / -18.47 / -16.84 / -16.48 | final -14.78.
- **G5 spectrum**, 2 - 6 kHz share in %, after (before; base): ending 3.21 (3.32; 4.32), arrival 3.29 (3.44; 3.80), words 0.32
  (0.52; 0.96), mark 0.10 (2.19; silent), letters 0.94 (1.30; 3.63), final 0.45 (0.60; 0.12); climax 2.81 / 3.49. Above 8 kHz
  0.011 (0.015). Below 40 Hz after 60 s at most -35 dBFS (arrival -27).
- **G5 roughness**, estimator P, after (before; base): arrival 0.0435 (0.0473; 0.0454), words 0.0351 (0.0367; 0.0309), mark
  0.0380 (0.0486; silent), letters 0.0401 (0.0394; 0.0174), final 0.0301 (0.0316; 0.0284), ending 0.0384 (0.0404; 0.0320);
  climax 0.0560. Estimator E: arrival 0.0670 (0.0840; 0.0621), words 0.0749 (0.0787; 0.0897), letters 0.0820 (0.0911; 0.0969),
  final 0.0159 (0.0245; 0.0184).
- **G5 clicks**: detectors A and B 0 events (base 0); LPC detector 2 events (A5g 3), all on cues, the strongest at letter 4
  (28 sigma at -64.8 dBFS; base 36 sigma at -60.2 dBFS). **Static stacks**: none (0.00 s with 3 or more steady partials).
  **Level steps outside the cues**: largest rise +1.80 LU per 100 ms at 64.17 s (mark; before +2.26), largest fall -2.52 LU
  at 59.43 s (before -3.02).
- **Width** (side / mid, dB), after (before; base): arrival -10.9 (-10.6; -10.4), bed 58.8 - 60 s -9.0 (-8.0; -7.5), word 1
  -9.7 (-13.1; -10.1), word 2 -10.5 (-16.1; -8.0), word 3 -10.6 (-10.6; -13.8), mark -15.3 (-13.8), letters -15.7 / -16.1 /
  -16.0 / -17.8 (-13.2 / -13.5 / -11.2 / -15.0; base -19.2 / -19.5 / -17.8 / -20.1), final -10.4 (-15.3; -10.6).
- **Mono by section**, mono-sum change in dB, after (before; base): arrival -0.36 (-0.38; -0.40), words -0.38 (-0.24; -0.37),
  mark -0.13 (-0.14; -0.01), letters -0.09 (-0.20; -0.05), final -0.37 (-0.12; -0.43), ending -0.35 (-0.34; -0.41).

### Weak points after the repair (in addition to section 3)

1. **Letters 3 and 4, metric B 0.29 / 0.31 against the base's 0.21 / 0.15.** No partial is cancelled any more (deepest notch
   of a main pitch 4.2 dB; worst partial ripple 2.0 / 2.8 dB peak-to-peak, base 4.8 / 2.2). What remains was traced on the
   stems: the reverb's own answer to the plucked note moves between 11 and 25 dB under the dry note while it builds up
   (letter 4, 830 Hz: wet -43 ... -32 dBFS against dry -15 ... -23), and in A5 the motif decays where A4's motif swelled, so
   the wet part weighs about 8 dB more. Lowering it means changing the letters' reverb, i.e. the composer's sound; not done.
2. **Word 2 is still 2.5 dB narrower than the base** (-10.5 against -8.0 dB). The words' mono-sum loss is already at the
   base's (-0.38 against -0.37 dB, 0.01 dB worse); the bass and the sub stay centred. More width would cost mono.
3. **The letters are 2.5 - 4.8 dB narrower than in the first A5** (still 1.8 - 3.5 dB wider than A4): the string line was the
   wide element, and part of the old width was the cancellation itself (different notches left and right). Their mono loss
   fell from 0.20 to 0.09 dB. The bed's side / mid ratio fell 1.0 dB (now 1.5 dB under the base) although its side level rose
   1.7 dB: the mid rose 3.9 dB (59 - 60 s: mid -21.4, side -30.4 dBFS; base -25.3, -32.1).
4. **Arrival, G#5 at the end of the bloom's release**: at 59.60 s G#5 is 9.7 dB under the base for one 50 ms step (-50.2
   against -40.5 dBFS mono; left channel 17.7 dB under its line for 53 ms at 59.69 s, at -59 dBFS) and 3 - 7 dB under it at
   59.70 - 59.75 s. Before the repair the same spot was -47.5 dBFS. Everywhere else from 58.0 to 59.55 s G#5 is at or above
   the base (59.3 s: 10 dB above). B5 dips 11.7 / 14.9 / 12.1 dB for 12 - 72 ms at 58.47 s (base 28.5 / 20.5 / 18.0 dB).
5. **Letter 4's onset measure is 0.17 ms later than the base's** (explained under G4); with a 10 dB threshold letter 2 is
   0.9 ms and letter 4 0.9 ms later than in A4 (+4.98 | +4.12 and +3.44 | +2.50 ms), with 6 dB both are earlier.
6. **The montage gain depends on single loudness blocks.** Blocks starting at 60.4, 61.8, 64.5, 64.6 and 68.9 s lie within
   0.2 LU of the gate; each one that crosses moves the gain by about 0.006 dB. Any later change of a level in the ending must
   be followed by `_is/onarim/kazanc.py` and a new check of G2.
7. **Letters sit 0.5 dB to the right** (L-R -0.53 dB; before the repair -0.51; A4 +0.03): not changed, the repair did not
   cause it and a trim would move the image of the motif.
8. The words now hold longer: momentary loudness 0.75 s after each word is 0.5 - 1.0 LU higher than before the repair
   (60.75 s -28.4 against -29.0; 62.0 s -26.4 against -27.4; 63.25 s -25.1 against -25.6).

### Deviations of the repair

- The mark was first made 2 dB louder (rounds t07 / t08) and then put back: it disturbed the onset of letter 1 or its own hold.
- Two unused helpers of the first version (`korno`, `ped_e`: the detuned three-oscillator pad) were removed from the ending
  code; the final renders gave the same md5 as the working driver before the removal.
- 18 further renders, one at a time: 11 driver rounds A5 (`_is/onarim/t00` = the first A5 reproduced ... `t10` = final), 1 driver
  round A5g (`g10`), 6 final renders (each script: filled cache, EMPTY cache, and once more after the last docstring edit).
  Total with the composer's 31: 49.

### Tools of the repair (`_is/onarim/`)

`sur.py` (driver over `icra -> miks -> master`, same md5 as the full render), `tur.sh NN [g]` (one round: render + self-check),
`lab.py` (`iz` notch against the decay line, `seyir` level of one partial over time, `gen` width / bed / mono), `kusur.sh`
(every reported notch again), `vuru.py` (measurer's metric B), `govde_faz.py` / `govde_ms.py` (level and phase of one frequency
per stem; mid / side per stem), `denge.py` (which `DENGE_SON` trim restores the balance bar), `kazanc.py` (loudness gate and the
montage gain). Logs: `tNN.log`, `tNN_olc.log`, `tNN_gen.log`, `t10_kusur.log`, `t10_tam.log`; full self-check of the delivered
files: `_is/olc_A5_onarim.log`, `_is/olc_A5g_onarim.log`; final renders: `_is/onarim/son_A5_1.log` ... `son_A5_3.log`, `son_A5g_1.log` ... `son_A5g_3.log`.


## 1. What changed (ending only) and why

**(Composer's text. Changed by the repair: the mark's and the letters' top line and the harmony are pure pads fitted to the plucked
notes instead of string-ensemble samples / detuned pads; the bloom is fitted to the tutti; pan is by pitch. See "Onarım".)**

Unchanged: tempo 96 BPM, grid, all nine cue times, E major, the arrival tutti and its bass layers, the letters' motif
E4 B4 F#5 G#5, the master chain, everything before 56.25 s. The ending code is line for line the same in both takes.

| section | A4 / A4g (before) | A5 / A5g (after) | why |
|---|---|---|---|
| lead-in 56.25-57.5 | montage only | under the montage: rising harp arpeggio on the dominant (B3 F#4 B4 D#5 F#5 B5 D#6, no E, no A) from 56.875 s and a soft orchestral bass-drum roll (crescendo -12 -> 0 dB); both close 80-20 ms before the hit | the arrival is prepared instead of just happening; closing before the hit keeps the hit as sharp as in A4 (rise 10.6 dB, same as base) |
| arrival 57.5-60 | tutti hit, then decay to near silence (-32 LUFS at 59.75) | same tutti + "bloom": horns E4 G#4 B4 and strings E5 G#5 B5 swelling for 0.9 s after the hit; upward harp + piano cascade E4 B4 F#5 B5 E6 G#6 B6, each note softer; a soft bed (horns E4 B4, pad F#5 = the ninth) until 60 s | the hit opens up instead of only decaying; the screen goes light, the sound does too; no hole before the first word |
| words 60.0 / 61.25 / 62.5 | three separate soft tones (-32 ... -35 LUFS) | one phrase: A - B - C#m7, bass A2 - B2 - C#3 rising, top line C#5 - D#5 - E5. Each word = piano chord + harp (top note on the cue, inner notes rolled 24 ms apart) + warm synth-key body + plucked and held bass + a horn / string / pad swell that ANSWERS the hit; each word louder than the one before (+0.0 / +2.6 / +4.4 dB) | "effects" become harmony that moves towards the logo; 9 - 15 LU above A4 and rising |
| mark 64.0 | silence (-58 LUFS) | unaccented dominant swell A/B (bass B2, horns E4 A4, strings C#5 E5) with a rising harp figure, growing into the first letter | tension before the name; no accent, the mark is not a letter |
| letters 65.0 ... 66.875 | motif E4 B4 F#5 G#5, single notes (harp + piano + key), about -21 LUFS each, flat | same motif on top; added: octave below, horn / string line carrying it, I - IV - V - I over a pedal E (round pad, contrabass E2 + E1 sine), a soft timpani touch per letter; each letter louder (-18.5 / -18.0 / -17.1 / -16.6 LUFS) | the name is spelled as a cadence that arrives; "epic" by fullness and bass, not by brightness (2-6 kHz share 3.6 % -> 1.3 %) |
| final chord 67.5 | open fifth, -20.2 LUFS, gone by 70.3 s | full warm E major, root position: E2 (+E1 sine) / horns E3 B3 E4 / pads B4 E5 G#5 B5 E6 / piano + upward harp roll, timpani + deep bass drum; swells for 0.45 s, even decay over 3.5 s; digital zero from 71.5 s | the piece ends on its tonic with a third; -14.2 LUFS = 4.25 LU under the arrival |

Three findings of the measurement work that shaped the result:

1. **Unison cancellation.** Harp, piano and synth key playing the same pitch started with fixed, unrelated phases; their
   fundamentals cancelled by 2.5 - 7 dB (cascade F#5 -6.9 dB, word top notes -3.5 ... -3.9 dB, final B4 -4.4 dB). This was
   also true of **A4's own signature motif** (key body against the samples: -2.5 ... -4.4 dB broadband). New helpers `tel_es`
   (plucked note placed with the polarity that agrees with what already sounds at that pitch) and `tus_es` (key synthesised
   in the phase of the placed samples; the same method the montage already uses, "M1 repair") remove this. Side effect,
   intended: the letters are fuller at the same fader positions.
2. **Timpani at the arrival** (planned) measured destructive against the tutti's own low end; it was removed. The bloom
   and the cascade carry the "more" at 57.5 s instead.
3. **The string-ensemble sample fluctuates by itself** (+-5 dB rms on a held note). Sustained cores are therefore pure pads
   and solo horns; strings only colour. In the final chord the top is two pure pads (B5, E6) with one soft string note.


## 2. Guard rails -- measured

**(Numbers of the first A5 / A5g, before the repair. Current values: section "Onarım".)**

### G3 delivery

| | A5 | A4 | A5g | A4g |
|---|---|---|---|---|
| format | PCM 24 bit, 48 kHz, 2 ch, 3 480 000 frames | same | same | same |
| integrated loudness | -16.000 LUFS | -16.00 | -16.000 LUFS | -16.00 |
| true peak (8x and 16x) | -1.973 dBFS | -1.97 | -1.973 dBFS | -1.97 |
| sample peak | -2.000 dBFS | -2.000 | -2.000 dBFS | -2.000 |
| limiter, largest gain reduction | 1.34 dB at 47.547 s (montage) | 1.35 dB | 1.77 dB at 54.397 s (montage) | 1.774 dB |
| limiter in the ending | lead-in 0.96 dB, arrival 1.11 dB, later 0 | arrival 0.97 dB | lead-in 1.58 dB, arrival 1.10 dB | -- |
| samples within 0.05 dB of the ceiling | 42 | 31 | 61 | 48 |
| last non-zero sample | 71.49917 s; all zero from 71.5 s | -- | 71.49917 s; all zero from 71.5 s | -- |
| DC (whole file) | L -2.9e-6, R -3.0e-6 | -- | L -3.5e-6, R -3.6e-6 | -- |

### G2 montage untouched (t < 56.25 s), delivered file against delivered base

| | A5 vs A4 | A5g vs A4g |
|---|---|---|
| one constant gain (least squares) | **-0.0087 dB** | **-0.0056 dB** |
| residual after removing it, whole span | -79.8 dB re signal | -81.4 dB |
| worst 100 ms window | -64.3 dB at 55.00 s | -67.8 dB at 50.60 s |
| largest residual sample | -61.9 dBFS at 55.061 s | -64.5 dBFS at 54.397 s |
| premaster montage vs base stems | -162 dB (float32 precision of the stored stems) | same |
| balance curve, bars 22 / 23 | +0.0006 / +0.0014 dB | -0.0008 / -0.0016 dB |

The residual is not content: it sits at the instants where the limiter works (a 0.009 dB gain offset moves the limiter's
gain curve by that much). The montage samples themselves are identical because every new note comes from NEW sampler aliases
(`s_arp`, `s_piyano`, `s_korno`, `s_yayli`, `s_kbas`, `s_cello`, `s_timp`): the old instruments' note lists, hence their
rendered sample batches, are byte-identical. The master's per-bar L/R balance curve would have moved bar 23 (and through its
smoothing bar 22); static L/R trims of the new lead-in / arrival layers (`DENGE_SON`) hold it within 0.002 dB.

### G1 same ending in both takes

`diff(_is/kod_A5.py, _is/kod_A5g.py)` is line for line the same as `diff(_is/orig/bestele_A4.py, _is/orig/bestele_A4g.py)`
(134 differing lines, compared with `cmp`): A5g is the A4g script with the very same patch (`_is/a5.patch`). Audio, A5g
against A5: 60 - 71.5 s gain -0.0383 dB, residual -77.0 dB (the bases differ there by -0.0414 dB / -81.3 dB: the two takes
have different master gains); 58 - 71.5 s residual -55.9 dB (bases -54.5 dB: tail of the differing montage).

### G4 cues

Method of the independent measurer (`olcum/s2_isaret.py`: 150 Hz high-pass, 2 ms RMS, time at which the level passes
pre-level + 50 % of the dB rise), ms after the cue:

| cue | A5 | A4 | A5g | A4g | rise dB new / base |
|---|---|---|---|---|---|
| 57.500 arrival | +4.88 | +4.85 | +4.81 | +4.79 | 10.6 / 10.6 (g: 12.0 / 12.0) |
| 60.000 word 1 | +1.60 | +2.92 | +1.60 | +2.92 | 17.6 / 13.0 |
| 61.250 word 2 | +1.21 | +3.02 | +1.21 | +3.02 | 29.7 / 22.0 |
| 62.500 word 3 | +1.15 | +1.04 | +1.15 | +1.04 | 29.8 / 27.9 |
| 65.000 letter 1 | +1.71 | -2.90 (*) | +1.71 | -2.90 (*) | 19.0 / 93.7 |
| 65.625 letter 2 | +1.38 | +3.58 | +1.38 | +3.58 | 13.1 / 13.6 |
| 66.250 letter 3 | +1.08 | +2.54 | +1.08 | +2.54 | 16.3 / 13.5 |
| 66.875 letter 4 | +1.77 | +1.77 | +1.77 | +1.77 | 14.5 / 13.4 |
| 67.500 final | +5.56 | +10.81 | +5.56 | +10.81 | 13.6 / 8.1 |

(*) not comparable: in A4 the letter rises out of digital silence (rise 93.7 dB), so the "50 % of the dB rise" point lies in
the filter's pre-smear; in A5 the mark swell sounds before it. The letter's samples start on the same sample as in A4.

Second view, independent of the first (`_is/ilk_ornek.py`: time at which the 150 Hz high-passed level first exceeds the
pre-cue level by 6 dB), ms, A5 | A4: 57.5 +5.77 | +5.60; 60.0 +1.83 | +2.54; 61.25 +0.48 | +2.85; 62.5 +1.35 | +1.42;
65.0 +2.06 | -1.00 (*); 65.625 +1.88 | +3.92; 66.25 +1.58 | +3.17; 66.875 +1.44 | +2.25; 67.5 +3.92 | +5.92. With a 10 dB
threshold letter 4 is later than in A4 (+3.88 | +2.50 ms) and word 3 by 0.06 ms; all others earlier or equal.

### Level arc (momentary loudness, LUFS; max of 400 ms windows 0.15 - 0.45 s after the cue)

| cue | A5 | A4 | diff | A5g | A4g |
|---|---|---|---|---|---|
| montage maximum | -10.57 | -10.56 | -0.01 | -10.64 | -10.64 |
| 57.5 arrival (at the hit) | -9.95 | -9.98 | +0.03 | -9.99 | -10.02 |
| arrival maximum | -9.81 at 58.04 s | -9.98 at 57.75 s | +0.17 | -9.84 at 58.04 s | -10.02 |
| 60.0 word 1 | -22.73 | -31.95 | +9.2 | -22.77 | -31.99 |
| 61.25 word 2 | -20.46 | -35.04 | +14.6 | -20.49 | -35.08 |
| 62.5 word 3 | -19.58 | -32.80 | +13.2 | -19.62 | -32.84 |
| 64.0 mark | -29.55, -26.5 at 64.75 | -58.08 | +28.5 | -29.59 | -58.12 |
| 65.0 letter 1 | -18.46 | -20.84 | +2.4 | -18.50 | -20.88 |
| 65.625 letter 2 | -18.01 | -20.72 | +2.7 | -18.04 | -20.76 |
| 66.25 letter 3 | -17.14 | -21.93 | +4.8 | -17.18 | -21.98 |
| 66.875 letter 4 | -16.64 | -20.76 | +4.1 | -16.68 | -20.80 |
| 67.5 final chord | -14.20 | -20.24 | +6.0 | -14.24 | -20.28 |

Arc as planned: words rising, letters above the words and rising, final chord above the letters and 4.25 LU under the hit,
nothing above the arrival. Curve every 0.25 s (window centre), A5 / A4:

```
t     57.50 57.75 58.00 58.25 58.50 58.75 59.00 59.25 59.50 59.75 | 68.00 68.50 69.00 69.50 70.00 70.50 71.00 71.25
A5    -10.9 -10.0  -9.9 -10.2 -11.3 -11.6 -13.4 -19.4 -25.4 -29.5 | -16.2 -20.8 -24.6 -29.4 -36.4 -44.8 -53.8 -64.4
A4    -11.2 -10.0 -10.6 -11.5 -12.3 -12.2 -14.0 -20.8 -27.9 -32.4 | -21.4 -24.8 -27.4 -26.8 -34.2 -54.3 -70.9 -78.8
```

Loudness steps over 100 ms away from the cues (56.3 - 71 s): largest rise +2.26 LU at 64.17 s (start of the mark swell;
A4 +0.75), largest fall -3.02 LU at 59.18 s (the tutti's own decay). Envelope steps over 50 ms per section
(`_is/zarf_adim.log`), A5 | A4: lead-in +6.1 | +5.8 dB at 56.915 s (the montage's own note; A5g +10.1 | A4g +10.1),
arrival +1.7 | +1.4, words +1.1 | +1.8, mark +4.1 | 0.0 (swell onset), letters +0.7 | +2.4, final +0.6 | +0.5.

### G5 spectrum (energy shares in %, new (base))

| section | 2-6 kHz A5 (A4) | 2-6 kHz A5g (A4g) | > 8 kHz A5 (A4) | < 40 Hz level dBFS A5 (A4) |
|---|---|---|---|---|
| lead-in 56.25-57.5 | 5.65 (5.98) | 4.76 (4.97) | 0.034 (0.036) | -28.1 (-28.2) |
| arrival 57.5-60 | 3.44 (3.80) | 3.44 (3.80) | 0.005 (0.006) | -31.3 (-31.2) |
| words 60-64 | 0.52 (0.96) | 0.52 (0.96) | 0.000 (0.000) | -66.9 (-66.9) |
| mark 64-65 | 2.19 (0.03) | 2.19 (0.03) | 0.000 (0.000) | -80.7 (-84.1) |
| letters 65-67.5 | 1.30 (3.63) | 1.30 (3.63) | 0.000 (0.000) | -46.5 (-90.5) |
| final 67.5-71.5 | 0.60 (0.12) | 0.60 (0.12) | 0.000 (0.000) | -40.3 (-48.1) |
| ENDING 56.25-71.5 | 3.32 (4.32) | 3.18 (4.07) | 0.011 (0.015) | -35.8 (-36.3) |
| reference: montage climax of the base, bars 20-23 / 22-23 | 2.82 / 3.53 | 2.69 / 3.42 | 0.018 / 0.025 | -30.7 / -29.0 |

The new layers LOWER the 2-6 kHz and > 8 kHz shares where the montage or the tutti sound (lead-in, arrival), and the
letters are much darker than before. Mark and final chord have more than A4's (which was silence / an open fifth) but stay
below the climax. Sub-40 Hz per 0.5 s: the largest value after the arrival is -34 dBFS at the final chord's onset
(arrival: -27 ... -29 dBFS), so no build-up beyond the arrival's.

### G5 roughness and beating (three estimators; new (base))

| section | P: Plomp-Levelt over spectral peaks, mean | E: 20-150 Hz envelope fluctuation, mean | slow beating 1.5-16 Hz |
|---|---|---|---|
| lead-in | 0.0618 (0.0569) | 0.1351 (0.1310) | 0.524 (0.528) |
| arrival | 0.0473 (0.0454) | 0.0840 (0.0621) | 0.264 (0.234) |
| words | 0.0367 (0.0309) | 0.0787 (0.0897) | 0.443 (0.552) |
| mark | 0.0486 (0.0228) | 0.1163 (2.38: silence) | 0.352 (silence) |
| letters | 0.0394 (0.0174) | 0.0911 (0.0969) | 0.470 (0.369) |
| final | 0.0316 (0.0284) | 0.0245 (0.0184) | 0.248 (0.178) |
| ENDING | 0.0404 (0.0320) | 0.0755 (0.2198) | 0.524 (0.615) |
| reference: base climax bars 20-23 / 22-23 | 0.0553 / 0.0567 | 0.1415 / 0.1540 | 0.463 / 0.469 |
| A5g: lead-in, ENDING | 0.0668 (0.0620), 0.0408 (0.0324) | 0.1886 (0.1882), 0.0806 (0.2253) | 0.657 (0.673), 0.587 (0.748) |

Per-partial level ripple of the final chord, 68.1 - 70.4 s (`_is/vuru.py`, rms in dB): new E3 0.67, E4 1.60, B4 1.19,
E5 0.85, G#5 0.87, B5 1.91, E6 1.40; A4's chord partials 1.9 - 7.8 (E4 7.77). The new chord is steadier than the old
open fifth although it has more notes.

### G5 clicks, static stacks

- Detector A (second difference) 0 events (base 0); detector B (burst above 14 kHz) 0 (base 0), 56.25 - 71.5 s, both takes.
- Detector C (LPC residual > 14 sigma; method of `olcum/s7_tik.py`) on the file: new 3 events, base 4; all within a few ms
  of letter cues 2 and 4 (z 14.6 - 14.9 at -64 ... -72.5 dBFS; base at the same instants z 16 - 36): note onsets.
- Detector C on the difference signal (new - gain x base): A5 8 events = 5 at cue onsets + 3 at 56.291 - 56.302 s; A5g 12 =
  cue onsets + first harp note (56.879 - 56.894 s) + 56.277 s. The events at 56.28 - 56.30 s are the limiter: new and base
  are both at the -2.00 dBFS ceiling there and the bass-drum roll changes its gain curve by a fraction of a dB.
- Largest sample-to-sample step in the ending: -17.4 dBFS at 58.833 s (base -18.1 at 56.259 s; low-frequency content).
- "Organ test" (spectral peak present in >= 95 % of a 2 s window with level range < 2 dB): none in any new section; the
  only steady partial is the montage's 64 Hz for 0.17 s (base 0.30 s). No stack of 3 or more anywhere. Every sustained
  layer has a written dynamic curve (swell and decay), none is level-flat.

### Mono compatibility (new (base))

| | L/R correlation | level change of the mono sum |
|---|---|---|
| whole file A5 (A4) | 0.827 (0.823) | -0.39 dB (-0.40) |
| ENDING | 0.848 (0.822) | -0.34 dB (-0.41) |
| lead-in / arrival / words / final | 0.805 (0.793) / 0.833 (0.823) / 0.892 (0.837) / 0.943 (0.812) | -0.45 (-0.47) / -0.38 (-0.40) / -0.24 (-0.37) / -0.12 (-0.43) |
| mark / letters | 0.926 (0.665) / 0.908 (0.976) | -0.14 (-0.01) / -0.20 (-0.05) |

Better or equal overall and in four sections; in the mark and the letters the mono sum loses 0.13 - 0.15 dB more than in A4
(A4 had almost mono single notes there). Below 120 Hz the correlation is 0.9995 - 1.0000 everywhere.

### G6 reproducibility, G7 nothing else

- Each script was run three times into different directories (twice with the filled note cache, once with an EMPTY cache
  via `KENZ_MUZIK_ONBELLEK`), plus once with `--govde`: always the md5 above. The working driver (`_is/onizle.py`) calls the
  same `icra -> miks -> master` functions and produced the same md5 as the full render.
- `--cikti`, `--govde`, `kaynak_denetle()`, the protection of an existing delivered file are kept; `TESLIM_MD5` and the
  docstrings are updated (section "A5'TE DEGISEN" / "A5g'DE DEGISEN").
- Outside the docstring the final scripts differ from the code copies `_is/kod_A5.py` / `_is/kod_A5g.py` in exactly three
  statements: `TESLIM_MD5`, the argparse description, the md5 message. `rapor.md`, `rapor_a4g.md`, `ref/`, `olcum/` untouched.


## 3. Weak points (honest)

**(Written before the repair. Changed since: point 5 -- the arrival's maximum is at the hit again (-9.97 LUFS at 57.75 s); point 6
-- +1.80 LU per 100 ms; point 7 -- arrival 0.93 dB, lead-in 0.97 / 1.59 dB, 34 / 54 samples at the ceiling; point 10 -- the string
sample no longer carries the mark's and the letters' line; point 13 -- letters 0.04 dB, mark 0.12 dB more mono loss than A4;
point 14 -- up to 0.0018 dB; point 15 -- largest step in the end fade -67.8 dBFS. Points 1 - 4, 8, 9, 11, 12 stand.)**

1. **Nobody listened.** "More beautiful" is the client's ear's verdict; the numbers only say fuller, darker, steadier,
   louder in a planned arc.
2. **Roughness "not worse than the base ending" does not hold literally.** The base ending was single notes and an open
   fifth; estimator P is higher in every new section (lead-in +9 %, arrival +4 %, words +19 %, letters x2.3, final +11 %),
   estimator E is higher in the arrival (0.084 vs 0.062) and the final chord, the slow-beating figure is higher in arrival,
   letters and final. All P values stay below the montage climax (0.055 - 0.057) except the lead-in, where the montage itself
   is the cause (base 0.057 / A4g 0.062). The per-partial ripple of the final chord is clearly better than A4's.
3. **2-6 kHz share of the lead-in (5.65 %, A5g 4.76 %) is above the climax average (2.8 - 3.5 %)**; that is the unchanged
   montage in that second (base 5.98 % / 4.97 %), the new layers lower it. The arrival (3.44 %) is below the base's 3.80 %
   and below the bars 22-23 figure but above the bars 20-23 average.
4. **Onset lags:** at 57.5 s the lag is 0.03 ms (A5g 0.02 ms) and at 62.5 s 0.11 ms above the base's in the measurer's
   method; in the second view the arrival is 0.17 ms later than A4's, and letter 4 crosses +10 dB 1.4 ms later than in A4
   (it crosses +6 dB 0.8 ms earlier). Letter 1 cannot be compared (A4 rose from digital silence).
5. **The arrival's loudness maximum is now 0.54 s after the hit** (-9.81 LUFS, 0.14 LU above the value at the hit): the
   bloom, by design; the hit itself is as loud and as sharp as in A4.
6. **Mark swell:** momentary loudness rises 2.26 LU per 100 ms at 64.17 s and the envelope +4.1 dB per 50 ms; it is the
   only place besides the cues where the level moves that fast. It may read as a soft entrance rather than a swell out of
   nothing.
7. **Limiter:** 1.11 dB at the arrival (A4 0.97), up to 0.96 dB (A5) / 1.58 dB (A5g) in the lead-in; 42 / 61 samples at
   the ceiling instead of 31 / 48. All within the 2 dB rule; none in words, letters or final chord.
8. **LPC click detector** still fires at the onsets of letters 2 and 4 (weaker and fewer than in A4) and, on the difference
   signal, at the first lead-in harp note in A5g.
9. **Lead-in arpeggio is subtle:** each note adds only +0.7 ... +4.8 dB in its own band over the montage (cascade notes
   +2.6 ... +11.2 dB over the tutti). Louder would have changed the master gain and the montage's balance curve.
10. **String-ensemble fluctuation** (+-5 dB rms on held notes, a property of the sample) remains in the bloom, the word top
    line and the letters' string line; these notes are supported by pure pads, not replaced.
11. **Polarity alignment across channels is approximate:** it is measured before the channel EQ / reverb, whose phase
    differs per channel; measured gains after alignment are 3 - 6 dB, not the theoretical maximum.
12. **A4's signature motif changed in timbre** (same notes, same times): its three layers now add instead of partly
    cancelling. The second letter's samples start 3 ms before the cue because the B4 samples open late (-6 dB only after
    5.8 / 6.7 ms).
13. **Mono, section by section:** mark and letters lose 0.13 - 0.15 dB more in mono than A4; the letters sit 0.5 dB to the
    right (L-R -0.51 dB; A4 +0.03).
14. **`DENGE_SON`** (static L/R trims of the lead-in / arrival layers) is one compromise for both takes; the montage's
    balance curve moves by up to 0.0016 dB.
15. The final chord's tail is longer (-53.8 LUFS at 71.0 s; A4 -70.9): the 0.5 s end fade works on more signal
    (largest step in the fade -66.8 dBFS; A4 -88.8).


## 4. Deviations from the plan

- Preview path = a driver over the full render path (same functions; proven by md5) instead of a partial render.
- Lead-in: bass-drum roll instead of a timpani roll (the timpani roll raised roughness against the montage); harp arpeggio
  of chord notes instead of a pentatonic glissando.
- Arrival: no added timpani (destructive with the tutti). "add9" appears only as the cascade's F#5 and the bed's ninth;
  sustained seconds inside one octave were measured to beat.
- Word 1 is plain A major (no add9), word 3 C#m7.
- Final chord: upper voices are pure pads with one soft string note (B5), not a string section.
- Letters: the motif's layers were re-phased (weak point 12); second letter's samples 3 ms early.
- New constants `DENGE_SON`; channel 'kart' gain changed (-5 dB) after the phase alignment made its content louder.


## 5. Tools and reproduction

- `python3 bestele.py --cikti A5` and `python3 bestele_a4g.py --cikti A5g` (about 1 minute each; ONE at a time).
- `_is/olc_son.py NEW.wav BASE.wav [json]`: the self-check (G2 - G5; reproduces the methods of `olcum/s2_isaret.py`,
  `olcum/s7_tik.py`); `_is/onizle.py`: driver with master-gain, limiter-per-region, balance-curve and premaster-identity
  report; `_is/lab.py`, `_is/lab2.py` (per-note audibility), `_is/vuru.py` (per-partial ripple), `_is/zarf_adim.py`,
  `_is/ilk_ornek.py`.
- Sources of the ending: `_is/bitis_sabit.txt` (constants), `_is/bitis_icra.txt` (performance code), spliced by
  `_is/yaz2.py`; port to the second take: `_is/a5.patch`; headers: `_is/baslik.py`.
- Renders: 3 baseline (A4, A4g, A4g with stems) + 17 working rounds A5 + 4 A5g + 6 final + 1 `--govde` check = 31, always
  one at a time.
