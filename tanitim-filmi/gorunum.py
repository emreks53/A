"""Film-look module for the Kenz brand film renderer.

    frame = texture(composite_text(grade(src)), frame_index, seed)

grade()   : colour / tone / optics   (clean digital stock  ->  analog, print-like reference look)
texture() : per-frame analog layer   (grain, flicker, gate weave, dust)  -- applied AFTER the text

Only numpy + cv2 (+ stdlib).  All images are float32 RGB in [0, 1], shape (H, W, 3).
Every spatial quantity is expressed relative to a 720-line frame and scaled with H / 720.
The numbers the implementation is based on are in LOOK_INFO (measured on the reference) and PARAMS.
"""
import math

import cv2
import numpy as np

__all__ = ["grade", "texture", "LOOK_INFO", "PARAMS"]

# --------------------------------------------------------------------------------------------------
# Tunable recipe (final values after the A/B rounds, see spec.json for the history)
# --------------------------------------------------------------------------------------------------
PARAMS = dict(
    # ---- optics (linear light) ----
    soft_sigma=1.00,            # lens softness, gaussian sigma in px @720p (tuned for 336p previews; ~1.3 for true HD sources)
    bloom_thresh=0.50,          # linear-luminance threshold where highlights start to glow
    bloom_boost=2.2,            # energy boost of clipped highlights (stock clips at 1.0, film does not)
    bloom_core_sigma=0.0065,    # x H : tight diffusion glow
    bloom_core_amt=0.20,
    bloom_wide_sigma=0.034,     # x H : wide veil
    bloom_wide_amt=0.020,
    bloom_tint=(1.00, 0.84, 0.62),
    hal_sigma=(0.0107, 0.0244),   # x H : red/orange halation, two gaussians ~ the measured exponential tail (e-fold 7.5 px @656p)
    hal_amt=(0.10, 0.115),      # ~ half of the strongest reference case; (0.153, 0.182) + core 0.29 reproduces that case exactly
    hal_tint=(1.00, 0.30, 0.05),
    vignette=0.035,             # corner darkening (linear light); reference montage shows ~none
    # ---- colour response (linear light, rows sum to 1 => neutrals untouched) ----
    matrix=((0.950, 0.050, 0.000),
            (0.040, 0.865, 0.095),
            (0.010, 0.040, 0.950)),
    density=((0.800, 0.140, 0.060),   # crosstalk in log ("density") space: saturated colours get denser,
             (0.040, 0.840, 0.120),   # yellow -> gold, pure primaries top out around V = 0.63-0.67 (reference 0.56-0.71)
             (0.050, 0.080, 0.870)),
    log_floor=0.004,            # linear offset inside the log (limits chroma amplification in the blacks)
    sat_low=0.40,               # subtractive ("density") saturation in shadows / mids
    sat_high=0.20,              # less boost near white (highlights go cream)
    sat_knee=(0.80, 1.10),      # encoded max-channel range over which sat_low blends to sat_high
    # ---- tone (display-encoded) ----
    black=(0.043, 0.047, 0.059),      # lifted, slightly cool blacks (reference 11/12/15 of 255)
    white=(0.832, 0.787, 0.700),      # output for a clipped stock white (reference whites are cream: 211/204/182 ... 217/205/183)
    white_max=(0.851, 0.805, 0.718),  # asymptote for bloom-boosted over-range highlights
    black_fade=6.0,             # the cool black tint decays as (1-S)^p -> gone by the lower mids
    warm_pow=2.6,               # the warm white tint grows as S^q -> neutral mids, cream highlights
    mid_magenta=0.006,          # tiny green dip in the mids (reference neutral mid = 91/88/90)
    mid_gamma=1.18,             # > 1 = denser mid-tones
    toe=0.060,                  # toe strength (shadow compression towards the lifted black)
    shoulder_knee=0.60,         # where the highlight roll-off starts (curve domain)
    # ---- per-shot drift (different stocks / scans) ----
    drift_tint=0.010,           # +- on R/B white & black balance
    drift_black=0.004,
    drift_gamma=0.035,
    drift_sat=0.05,
    # ---- texture ----
    grain_amp=0.013,            # luma grain RMS at mid grey, display units (3.1/255; see LOOK_INFO["grain_calibration"])
    grain_chroma=0.55,          # per-channel independent part relative to the shared part
    grain_fine_sigma=0.45,      # px @720p
    grain_coarse_sigma=1.20,    # px @720p
    grain_coarse_mix=0.30,      # amplitude share of the coarse (clumping) component
    grain_shape=(0.50, 2.20, -2.40),   # amp(Y) = c0 + c1 Y + c2 Y^2 : 0.5 at black, 1.0 at Y~0.45, 0.72 at 0.8, 0.3 at white
    flicker=0.0022,             # per-frame gain sigma (reference: 0.06-0.23 %)
    flicker_slow=0.0015,
    weave_px=0.07,              # gate weave amplitude in px @720p (reference: < 0.1 px, i.e. at noise floor)
    weave_jitter=0.030,
    dust_white=0.9,             # mean white specks per frame (reference clean shots: 0-2, median 1)
    dust_dark=0.28,
    hair_prob=0.022,            # fibre / hair, single frame
    scratch_prob=0.05,          # per 6-frame slot, lasts 1-3 frames
    # ---- end card (texture(on_card=True)) ----
    card_grain=0.0025,          # very fine residual grain (reference capture: <= 0.1/255 survives)
    card_edge=0.055,            # edge shading: -5.5 % at the frame edge ...
    card_edge_len=0.058,        # ... e-fold length as fraction of H  (60 px falloff @656p)
    card_mottle=0.0045,         # static paper mottle RMS (1.2/255 at large scale)
    card_specks=14,             # static faint light specks
    card_blotches=3,            # static pale scuffs (the reference card shows a few, e.g. right of the text)
)

# --------------------------------------------------------------------------------------------------
# What was measured on the reference (see spec.json for the full dump)
# --------------------------------------------------------------------------------------------------
LOOK_INFO = dict(
    reference="ref/ref_crop.mp4 1166x656, 60 fps capture; montage 0-17.75 s, card 17.8-29 s",
    content_fps=25.07,                       # unique frames: repeat pattern 2/3 capture frames (mean 2.4)
    shot_lengths_frames="multiples of 16 (0.64 s); push-in ~ +2.1 %/frame (x1.68/s), centred, constant",
    black_level_rgb8=(11, 12, 15),           # median of dark backgrounds; darkest 1 % = (7.5, 7.6, 12.7)
    black_per_shot_p1_rgb8="9-22 / 10-23 / 10-27",
    white_p999_per_shot_rgb8_median=(205, 186, 168),
    white_specular_rgb8=((211, 204, 182), (231, 220, 207), (204, 198, 196)),   # light disc, nebula core, x-ray
    luma_percentiles8={"p1": 10.9, "p5": 14.0, "p25": 25.6, "p50": 54.6, "p75": 104.4, "p95": 160.3, "p99": 184.3, "p99.9": 198.6},
    neutral_axis_rgb8={"shadow": (15, 15, 17), "mid": (91, 88, 90), "high": (204, 198, 196)},   # x-ray shot
    saturation={"hsv_s_mean": 0.40, "hsv_s_p90": 0.70, "chroma_mean8": 38.9, "chroma_p90_8": 93, "chroma_p99_8": 129},
    grain_surviving_capture={"temporal_sigma8_flat_blocks": "0.28-0.46 (0 in codec-skipped darks)", "rgb_sigma8": (0.50, 0.40, 0.48),
                             "cb_cr_sigma8": (0.30, 0.33), "acf_lag1": 0.62, "acf_lag2": 0.38,
                             "note": "two compression generations removed most grain; amplitude calibrated by round-trip simulation"},
    softness={"edge_10_90_px_p5": 3.25, "edge_10_90_px_p10": 4.0, "edge_10_90_px_median": 7.75, "at": "1166x656",
              "text_edge_sigma_px": 0.75, "implied_footage_sigma_px": 1.25},
    halation={"red_excess_lin_vs_px": {10: 0.107, 14: 0.060, 17: 0.036, 20: 0.027, 25: 0.012, 30: 0.008},
              "efold_px": 7.5, "green_core_sigma_px": 4.0, "wide_glow_reach_px": 25, "at": "1166x656"},
    vignette={"montage": "none measurable (full-frame texture shots: corners 0.9-1.5 x centre, content driven)",
              "card_edge_ratio": 0.944, "card_edge_falloff_px": 60, "card_corner_ratio": 0.92},
    flicker_sigma_pct={"montage_clean_shots": (0.06, 0.23), "card": 0.002},
    gate_weave_px={"montage_robust_sigma": (0.10, 0.15), "card_text_sigma": (0.029, 0.005), "note": "at measurement noise floor"},
    dust={"white_specks_per_frame_clean_shots": "0-2 (median 1.0)", "dark_specks_per_frame": 0.25, "area_px_median": "5-12 @656p"},
    chromatic_aberration={"radial_shift_px_at_corner": {"R-G": -0.001, "B-G": -0.002}, "note": "none measurable"},
    card={"rgb8_centre": (222.5, 215.8, 200.4), "ink_rgb8": (21, 18, 14), "temporal_noise_sigma8": 0.086,
          "static_texture_rms8": {"hp2": 0.33, "hp6": 0.62, "hp20": 1.20}},
    text={"colour": "pure white (max 255, p99.5 249)", "opacity": 1.0, "edge_sigma_px_656p": 0.75, "edge_sigma_rel_height": 0.00115,
          "stroke_px_656p": 2.6, "glow": "none (excess < 1/255 beyond 5 px)", "shadow": "none",
          "fade_in_frames": 3, "fade_out_frames": "1-2", "weave": "none (static overlay)"},
    grain_calibration={"method": "graded stock + texture -> x264 4 Mbit 1080p25 -> 1166x656 60 fps crf 23 -> same flat-block analysis",
                       "surviving_sigma8": {"amp 0.000": "0.38-0.54", "amp 0.013": "0.29-0.79", "amp 0.015": "0.69-0.96", "reference": "0.28-0.46"},
                       "note": "the capture cannot distinguish 'no grain' from grain below ~0.01; 0.013 is deliberately a little above it"},
    look_vs_reference_aggregate={"what": "40 random graded stock clips vs the whole reference montage (8-bit)",
                                 "darkest_1pct_rgb": {"look": (7.4, 7.5, 11.6), "ref": (7.4, 7.6, 12.7)},
                                 "brightest_0.1pct_rgb": {"look": (220.9, 209.6, 185.3), "ref": (217.0, 205.4, 183.4)},
                                 "hsv_s_mean": {"look": 0.383, "ref": 0.397}, "chroma_mean": {"look": 36.8, "ref": 38.9},
                                 "chroma_p90": {"look": 97, "ref": 93}, "chroma_p99": {"look": 153, "ref": 129}},
)

_LW = np.array([[0.2126, 0.7152, 0.0722]], np.float32)
_cache = {}


# --------------------------------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------------------------------
def _hash_u32(*vals):
    """Small deterministic integer hash (independent of PYTHONHASHSEED)."""
    h = 0x9E3779B9
    for v in vals:
        v = int(v) & 0xFFFFFFFF
        h ^= (v + 0x7F4A7C15 + ((h << 6) & 0xFFFFFFFF) + (h >> 2)) & 0xFFFFFFFF
        h = (h * 0x85EBCA6B) & 0xFFFFFFFF
        h ^= h >> 13
        h = (h * 0xC2B2AE35) & 0xFFFFFFFF
        h ^= h >> 16
    return h


def _rng(*vals):
    return np.random.default_rng(_hash_u32(*vals))


_LUT_N = 4096
_E_MAX = 1.40
_TONE_KEYS = ("black", "white", "white_max", "black_fade", "warm_pow", "mid_magenta", "mid_gamma", "toe", "shoulder_knee",
              "log_floor", "drift_tint", "drift_black", "drift_gamma", "drift_sat")


def _curve_S(e, mid_gamma, toe, knee):
    """Scalar tone curve on display-encoded values e in [0, _E_MAX] -> [0, ~1.1); S(1) is normalised later."""
    x = np.power(np.maximum(e, 0.0), mid_gamma)
    x = x * x / (x + toe) * (1.0 + toe)            # toe: zero slope at black, ~identity above
    over = np.maximum(x - knee, 0.0)
    span = 1.0 - knee
    x = np.where(x > knee, knee + span * (over / span) / (1.0 + 0.85 * over / span) * 1.0, x)
    return x


def _shot_luts(shot_seed):
    """Per-shot tone LUT (3 x _LUT_N, concatenated) and saturation drift."""
    P = PARAMS
    key = ("lut", int(shot_seed)) + tuple(P[k] for k in _TONE_KEYS)      # re-built if PARAMS are edited
    hit = _cache.get(key)
    if hit is not None:
        return hit
    r = _rng(1234, shot_seed)
    d = r.uniform(-1.0, 1.0, 6)
    tint = d[0] * P["drift_tint"]
    tint_b = d[1] * P["drift_tint"] * 0.5
    blk = d[2] * P["drift_black"]
    gam = 1.0 + d[3] * P["drift_gamma"]
    sat = 1.0 + d[4] * P["drift_sat"]
    black = np.array(P["black"], np.float64) + blk + np.array([-tint_b, 0.0, tint_b])
    white = np.array(P["white"], np.float64) + np.array([tint, 0.0, -tint])
    wmax = np.array(P["white_max"], np.float64) + np.array([tint, 0.0, -tint])
    e = np.linspace(0.0, _E_MAX, _LUT_N)
    e = np.maximum(e ** 2.2 - P["log_floor"], 0.0) ** (1.0 / 2.2)     # undo the log-domain offset (exact for neutrals)
    S = _curve_S(e, P["mid_gamma"] * gam, P["toe"], P["shoulder_knee"])
    S1 = float(_curve_S(np.array([1.0]), P["mid_gamma"] * gam, P["toe"], P["shoulder_knee"])[0])
    Sinf = float(S[-1])
    hi_span = max(Sinf - S1, 1e-6)
    lut = np.empty((3, _LUT_N), np.float32)
    lo = np.clip(S / S1, 0.0, 1.0)                              # 0 at black, 1 at a clipped stock white
    hi = np.clip((S - S1) / hi_span, 0.0, 1.0)                  # bloom over-range
    bn, wn = float(black.mean()), float(white[1])               # neutral black / white levels
    mg = (0.0, P["mid_magenta"], 0.0)
    for c in range(3):
        lut[c] = (bn + (wn - bn) * lo
                  + (white[c] - wn) * lo ** P["warm_pow"]       # split toning: warm (cream) highlights ...
                  + (black[c] - bn) * (1.0 - lo) ** P["black_fade"]   # ... cool lifted blacks ...
                  - mg[c] * 4.0 * lo * (1.0 - lo)               # ... neutral / faintly magenta mids
                  + (wmax[c] - white[c]) * hi)
    out = (np.ascontiguousarray(lut.reshape(-1)), np.float32(sat))
    if len(_cache) > 600:
        for k in [k for k in _cache if k[0] == "lut"][:300]:
            _cache.pop(k, None)
    _cache[key] = out
    return out


def _vignette(H, W):
    key = ("vig", H, W, PARAMS["vignette"])
    v = _cache.get(key)
    if v is None:
        yy = (np.arange(H, dtype=np.float32) - (H - 1) / 2) / (H / 2)
        xx = (np.arange(W, dtype=np.float32) - (W - 1) / 2) / (W / 2)
        r2 = (yy[:, None] ** 2 + xx[None, :] ** 2) / 2.0          # 1 at the corner
        m = 1.0 - PARAMS["vignette"] * r2 * r2
        v = np.ascontiguousarray(np.repeat(m[:, :, None], 3, axis=2).astype(np.float32))
        _cache[key] = v
    return v


# --------------------------------------------------------------------------------------------------
# grade
# --------------------------------------------------------------------------------------------------
def grade(img, shot_seed=0, strength=1.0):
    """Colour / tone / optics treatment.  img float32 RGB [0,1] (H,W,3) -> float32 RGB [0,1]."""
    P = PARAMS
    src = np.ascontiguousarray(img, dtype=np.float32)
    H, W = src.shape[:2]
    sc = H / 720.0
    lut, sat_drift = _shot_luts(shot_seed)
    r = _rng(99, shot_seed)
    hal_drift = 1.0 + 0.2 * (r.random() * 2 - 1)

    # ---- to (approximately) linear light ----------------------------------------------------
    lin = cv2.pow(np.maximum(src, 0.0), 2.2)       # NB: cv2.min/max with a python scalar only touch channel 0

    # ---- lens softness ----------------------------------------------------------------------
    if P["soft_sigma"] > 0:
        lin = cv2.GaussianBlur(lin, (0, 0), P["soft_sigma"] * sc)

    # ---- highlight bloom + halation (quarter resolution) -------------------------------------
    qw, qh = max(W // 4, 8), max(H // 4, 8)
    q = cv2.resize(lin, (qw, qh), interpolation=cv2.INTER_AREA)
    qy = cv2.transform(q, _LW)
    t = P["bloom_thresh"]
    hl = np.clip((qy - t) / (1.0 - t), 0.0, 1.0)
    hl = hl * hl * (P["bloom_boost"])                      # energy of (clipped) highlights
    qs = qh / 1.0                                          # sigmas are fractions of H -> px at quarter res
    src_rgb = q * (hl / np.maximum(qy, 1e-4))[:, :, None]   # highlight light, keeps its colour
    core = cv2.GaussianBlur(src_rgb, (0, 0), max(P["bloom_core_sigma"] * qs, 0.5))
    wide = cv2.GaussianBlur(src_rgb, (0, 0), P["bloom_wide_sigma"] * qs)
    bt = np.array(P["bloom_tint"], np.float32)
    glow = (core * P["bloom_core_amt"] + wide * P["bloom_wide_amt"]) * bt
    h1 = cv2.GaussianBlur(hl, (0, 0), max(P["hal_sigma"][0] * qs, 0.5))
    h2 = cv2.GaussianBlur(hl, (0, 0), P["hal_sigma"][1] * qs)
    hal = (h1 * P["hal_amt"][0] + h2 * P["hal_amt"][1]) * hal_drift
    glow += hal[:, :, None] * np.array(P["hal_tint"], np.float32)
    glow = cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR)
    lin = cv2.add(lin, glow)

    # ---- vignette ---------------------------------------------------------------------------
    if P["vignette"] > 0:
        lin = cv2.multiply(lin, _vignette(H, W))

    # ---- colour response --------------------------------------------------------------------
    lin = cv2.transform(lin, np.array(P["matrix"], np.float32))
    np.maximum(lin, 0.0, out=lin)
    L = cv2.log(lin + P["log_floor"])                      # "density" domain
    L = cv2.transform(L, np.array(P["density"], np.float32))
    Lm = cv2.max(cv2.max(L[:, :, 0], L[:, :, 1]), L[:, :, 2])
    m_enc = cv2.exp(Lm * (1.0 / 2.2))                      # encoded max channel
    k0, k1 = P["sat_knee"]
    tt = np.clip((m_enc - k0) / (k1 - k0), 0.0, 1.0)
    tt = tt * tt * (3.0 - 2.0 * tt)
    a = (P["sat_low"] + (P["sat_high"] - P["sat_low"]) * tt) * sat_drift + (sat_drift - 1.0)
    # c' = max * (c / max) ** (1 + a)   -> saturation up & denser where a > 0, pastel where a < 0
    L = L + (L - Lm[:, :, None]) * a[:, :, None]

    # ---- display encode + per-channel tone curve (split toning lives in the LUT) -------------
    e = cv2.exp(L * (1.0 / 2.2))
    np.minimum(e, _E_MAX - 1e-4, out=e)
    idx = (e * ((_LUT_N - 1) / _E_MAX)).astype(np.int32)
    idx += np.array([0, _LUT_N, 2 * _LUT_N], np.int32)
    out = np.take(lut, idx)

    if strength != 1.0:
        s = float(strength)
        out = cv2.addWeighted(out, s, src, 1.0 - s, 0.0)
        np.clip(out, 0.0, 1.0, out=out)
    return out


# --------------------------------------------------------------------------------------------------
# texture
# --------------------------------------------------------------------------------------------------
_N_TILES = 8
_PAD = 96


def _grain_tiles(H, W):
    """Pool of unit-variance grain fields, (H+PAD) x (W+PAD); crops/flips of these make each frame's grain."""
    key = ("grain", H, W, PARAMS["grain_fine_sigma"], PARAMS["grain_coarse_sigma"], PARAMS["grain_coarse_mix"])
    tiles = _cache.get(key)
    if tiles is None:
        sc = H / 720.0
        P = PARAMS
        rng = np.random.default_rng(20261202)
        tiles = []
        for i in range(_N_TILES):
            n = rng.standard_normal((H + _PAD, W + _PAD), dtype=np.float32)
            fine = cv2.GaussianBlur(n, (0, 0), max(P["grain_fine_sigma"] * sc, 0.3))
            fine /= fine.std()
            n2 = rng.standard_normal((H + _PAD, W + _PAD), dtype=np.float32)
            coarse = cv2.GaussianBlur(n2, (0, 0), P["grain_coarse_sigma"] * sc)
            coarse /= coarse.std()
            g = fine * (1.0 - P["grain_coarse_mix"]) + coarse * P["grain_coarse_mix"]
            g /= g.std()
            tiles.append(np.ascontiguousarray(g))
        _cache[key] = tiles
    return tiles


def _grain_crop(tiles, H, W, rng, tile_idx):
    t = tiles[tile_idx % _N_TILES]
    oy = int(rng.integers(0, _PAD + 1))
    ox = int(rng.integers(0, _PAD + 1))
    g = t[oy:oy + H, ox:ox + W]
    f = int(rng.integers(0, 4))
    if f & 1:
        g = g[::-1]
    if f & 2:
        g = g[:, ::-1]
    return g


def _card_maps(H, W, seed):
    """Static multiplicative map for the cream end card: edge shading + paper mottle + a few faint specks."""
    key = ("card", H, W, int(seed), PARAMS["card_edge"], PARAMS["card_edge_len"], PARAMS["card_mottle"], PARAMS["card_specks"],
           PARAMS["card_blotches"])
    m = _cache.get(key)
    if m is None:
        P = PARAMS
        rng = _rng(777, seed)
        yy = np.arange(H, dtype=np.float32)[:, None]
        xx = np.arange(W, dtype=np.float32)[None, :]
        L = P["card_edge_len"] * H
        # measured profile: 0.944 at the edge, 0.973 @ 35 px, 0.992 @ 70 px (of 656) -> sum of the 4 edge terms
        ed = (np.exp(-yy / L) + np.exp(-(H - 1 - yy) / L)) + (np.exp(-xx / L) + np.exp(-(W - 1 - xx) / L))
        m = 1.0 - P["card_edge"] * np.minimum(ed, 1.6)
        # paper mottle: sum of two low-frequency noise octaves, static
        mot = np.zeros((H, W), np.float32)
        for div, wgt in ((24, 1.0), (7, 0.45)):
            small = rng.standard_normal((H // div + 3, W // div + 3)).astype(np.float32)
            small = cv2.GaussianBlur(small, (0, 0), 1.0)
            up = cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC)
            mot += wgt * up / (up.std() + 1e-6)
        mot /= mot.std() + 1e-6
        m = m * (1.0 + P["card_mottle"] * mot)
        # a few static, very faint lighter specks (dust on the scan)
        sp = np.zeros((H, W), np.float32)
        sc = H / 720.0
        for _ in range(int(P["card_specks"])):
            cx, cy = rng.uniform(0.04, 0.96) * W, rng.uniform(0.05, 0.95) * H
            rad = rng.uniform(0.7, 2.2) * sc
            cv2.circle(sp, (int(cx), int(cy)), max(int(round(rad)), 1), float(rng.uniform(0.012, 0.03)), -1)
        sp = cv2.GaussianBlur(sp, (0, 0), 0.8 * sc)
        for _ in range(int(P["card_blotches"])):
            # pale irregular scuff: thresholded low-frequency noise inside a soft round window
            rad = int(rng.uniform(0.022, 0.045) * H)
            cx, cy = int(rng.uniform(0.08, 0.92) * W), int(rng.uniform(0.10, 0.90) * H)
            n = cv2.resize(rng.standard_normal((7, 7)).astype(np.float32), (2 * rad, 2 * rad), interpolation=cv2.INTER_CUBIC)
            yy2, xx2 = np.mgrid[-rad:rad, -rad:rad].astype(np.float32) / rad
            win = np.clip(1.0 - (xx2 * xx2 + yy2 * yy2), 0.0, 1.0)
            blot = cv2.GaussianBlur((n * win > 0.25).astype(np.float32) * win, (0, 0), 1.2 * sc) * float(rng.uniform(0.010, 0.018))
            y0, x0 = max(cy - rad, 0), max(cx - rad, 0)
            y1, x1 = min(cy + rad, H), min(cx + rad, W)
            sp[y0:y1, x0:x1] += blot[y0 - (cy - rad):y1 - (cy - rad), x0 - (cx - rad):x1 - (cx - rad)]
        m = (m + sp).astype(np.float32)
        m = np.ascontiguousarray(np.repeat(m[:, :, None], 3, axis=2))
        _cache[key] = m
    return m


def _draw_dust(img, frame_index, seed, strength, on_card=False):
    """Sparse single-frame dust specks, rare fibres and short-lived vertical scratches (in place)."""
    P = PARAMS
    H, W = img.shape[:2]
    sc = H / 720.0
    rng = _rng(31337, seed, frame_index)
    nw = int(rng.poisson(P["dust_white"] * strength))
    nd = int(rng.poisson(P["dust_dark"] * strength))
    items = [(1, 0)] * nw + [(0, 0)] * nd
    if rng.random() < P["hair_prob"] * strength:
        items.append((int(rng.random() < 0.6), 1))
    for white, kind in items:
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        if kind == 0:
            rad = float(rng.uniform(0.5, 1.9)) * sc * (1.0 if rng.random() < 0.88 else 2.2)
            box = int(math.ceil(rad * 3 + 4))
        else:
            box = int(rng.uniform(18, 46) * sc)
        x0, y0 = int(cx) - box, int(cy) - box
        x1, y1 = x0 + 2 * box + 1, y0 + 2 * box + 1
        mask = np.zeros((2 * box + 1, 2 * box + 1), np.uint8)
        if kind == 0:
            ax = (max(int(round(rad * 8)), 4), max(int(round(rad * 8 * rng.uniform(0.45, 1.0))), 3))
            cv2.ellipse(mask, (box * 8, box * 8), ax, float(rng.uniform(0, 180)), 0, 360, 255, -1, cv2.LINE_AA, 3)
            alpha = float(rng.uniform(0.35, 0.95))
            blur = 0.45 * sc
        else:
            n = 7
            ang = rng.uniform(0, 2 * math.pi)
            pts = []
            px, py = box - math.cos(ang) * box * 0.8, box - math.sin(ang) * box * 0.8
            for i in range(n):
                pts.append((px, py))
                ang += rng.normal(0, 0.45)
                px += math.cos(ang) * box * 1.6 / n
                py += math.sin(ang) * box * 1.6 / n
            pts = (np.array(pts) * 8).astype(np.int32).reshape(-1, 1, 2)
            cv2.polylines(mask, [pts], False, 255, max(int(round(0.9 * sc)), 1), cv2.LINE_AA, 3)
            alpha = float(rng.uniform(0.3, 0.7))
            blur = 0.5 * sc
        # keep specks and fibres out of the text band: a one-frame speck beside a letter reads as a diacritic
        if not on_card and 0.22 * W < cx < 0.78 * W and 0.39 * H < cy < 0.61 * H:
            continue
        m = cv2.GaussianBlur(mask.astype(np.float32) * (alpha / 255.0), (0, 0), max(blur, 0.3))
        # clip the patch to the frame
        sx0, sy0 = max(0, -x0), max(0, -y0)
        dx0, dy0 = max(x0, 0), max(y0, 0)
        dx1, dy1 = min(x1, W), min(y1, H)
        if dx1 <= dx0 or dy1 <= dy0:
            continue
        m = m[sy0:sy0 + (dy1 - dy0), sx0:sx0 + (dx1 - dx0)][:, :, None]
        roi = img[dy0:dy1, dx0:dx1]
        if white:
            col = np.array([0.93, 0.90, 0.84], np.float32)
        else:
            col = np.array([0.03, 0.03, 0.035], np.float32)
        roi += (col - roi) * m
    # scratches: decided per 6-frame slot so they persist 1-3 frames
    slot = frame_index // 6
    rs = _rng(4242, seed, slot)
    if rs.random() < P["scratch_prob"] * strength:
        start = int(rs.integers(0, 4))
        dur = int(rs.integers(1, 4))
        ph = frame_index - slot * 6
        if start <= ph < start + dur:
            x = rs.uniform(0.05, 0.95) * W + rng.normal(0, 0.4 * sc)
            ya, yb = sorted((rs.uniform(-0.2, 1.0) * H, rs.uniform(0.0, 1.2) * H))
            if yb - ya < 0.25 * H:
                yb = ya + 0.25 * H
            ya, yb = int(max(ya, 0)), int(min(yb, H))
            if yb > ya + 2:
                light = rs.random() < 0.7
                a = float(rs.uniform(0.10, 0.28))
                wpx = max(int(round(1.0 * sc)), 1)
                xi = int(np.clip(x + rs.normal(0, 0.5), 2, W - 3 - wpx))
                prof = (a * np.minimum(1.0, np.minimum(np.arange(yb - ya), np.arange(yb - ya)[::-1]) / (20.0 * sc))).astype(np.float32)
                roi = img[ya:yb, xi:xi + wpx]
                tgt = 0.9 if light else 0.04
                roi += (tgt - roi) * prof[:, None, None]


def texture(img, frame_index, seed=0, strength=1.0, on_card=False):
    """Per-frame analog layer (apply after the text composite).  Deterministic in (frame_index, seed)."""
    P = PARAMS
    src = np.ascontiguousarray(img, dtype=np.float32)
    H, W = src.shape[:2]
    sc = H / 720.0
    fi = int(frame_index)
    strength = float(strength)
    tiles = _grain_tiles(H, W)
    rng = _rng(555, seed, fi)
    # tile order: a seed-dependent offset + frame index => consecutive frames never share a tile
    base = _hash_u32(808, seed) % _N_TILES
    g0 = _grain_crop(tiles, H, W, rng, base + fi)

    if on_card:
        # flat cream card: static edge shading + paper mottle, a breath of fine grain; no flicker / weave / dust
        out = cv2.multiply(src, _card_maps(H, W, seed)) if strength > 0 else src.copy()
        if strength != 1.0 and strength > 0:
            out = cv2.addWeighted(out, strength, src, 1.0 - strength, 0.0)
        amp = P["card_grain"] * strength
        if amp > 0:
            g3 = cv2.merge([g0, g0, g0])
            out = cv2.addWeighted(out, 1.0, g3, amp, 0.0)
        return np.clip(out, 0.0, 1.0, out=out)

    if strength <= 0:
        return src.copy()

    # ---- gate weave: sub-pixel translation --------------------------------------------------
    t = fi / 24.0
    ph = _rng(909, seed).uniform(0, 2 * math.pi, 4)
    A = P["weave_px"] * sc * strength
    J = P["weave_jitter"] * sc * strength
    jx, jy = rng.normal(0, 1, 2)
    dx = A * (0.65 * math.sin(2 * math.pi * 0.63 * t + ph[0]) + 0.35 * math.sin(2 * math.pi * 1.87 * t + ph[1])) + J * jx
    dy = 0.7 * A * (0.65 * math.sin(2 * math.pi * 0.47 * t + ph[2]) + 0.35 * math.sin(2 * math.pi * 2.31 * t + ph[3])) + J * jy
    if abs(dx) + abs(dy) > 1e-4:
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    else:
        out = src.copy()

    # ---- flicker (global gain) --------------------------------------------------------------
    fl = 1.0 + strength * (P["flicker"] * float(rng.normal()) +
                           P["flicker_slow"] * math.sin(2 * math.pi * 0.9 * t + ph[0] * 1.7))

    # ---- grain: luma dependent amplitude, shared + per-channel component ---------------------
    Y = cv2.transform(out, _LW)
    c0, c1, c2 = P["grain_shape"]
    amp = (Y * c2 + c1) * Y + c0
    np.maximum(amp, 0.25, out=amp)
    amp *= P["grain_amp"] * strength
    c = P["grain_chroma"]
    norm = 1.0 / math.sqrt(1.0 + 0.5619 * c * c)          # keep the luma RMS independent of the chroma share
    g0a = g0 * amp
    chans = []
    for k in range(3):
        gk = _grain_crop(tiles, H, W, rng, base + fi + 2 + k * 2)
        chans.append(cv2.addWeighted(g0a, norm, cv2.multiply(gk, amp), norm * c, 0.0))
    g3 = cv2.merge(chans)
    out = cv2.addWeighted(out, fl, g3, 1.0, 0.0)

    # ---- dust / hair / scratches ------------------------------------------------------------
    _draw_dust(out, fi, seed, strength)
    return np.clip(out, 0.0, 1.0, out=out)
