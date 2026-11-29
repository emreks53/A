// world3_env.js — horizontal axis (camera x):
//   Dünya (painted by world3.js, x ≲ 1500)
//   → Berzah (x ≈ 1560…2960): a quiet Ottoman/Turkish Muslim cemetery on a gentle hillside behind a low rubble wall, seen from
//     outside at eye level in soft overcast afternoon light: cypresses, slender şâhide headstones (some with a plain carved turban /
//     kavuk / fez finial), plain footstones, low grassy earth mounds ("bir karış") with wild flowers, a few low stone borders.
//     No crosses, angels, crypts, candles, lettering, emblems, stars or moon. The inside of the grave is never shown.
//   → Âhiret (x ≈ 3050…4950): a shaded, deep-green garden beneath which a river flows (surface water, never from the sky),
//     pomegranates and a date palm with fruit hanging low (55:68, 69:23, 76:14), a two-tier köşk (39:20), no people, no sun,
//     no clouds, no celestial bodies, no rays; light is sourceless, soft and even.
// Ground-standing elements are OPAQUE whenever in view (the zones do not overlap in x); only the sky colour, the ground colour
// and the faint far hills blend with the camera position.
import { css, mix, lerp, clamp, invlerp, smooth, rng, noise1, fbm1, TAU, fillG, rough, roughen, ellipsePts, rectPts, crPts, bezPts, toPath, strokeG, sprite } from '../core.js';

export const ZONE = { world: 600, berzah: 2300, ahiret: 3950 };
export const EDGES = [-1e9, 1050, 2050, 2550, 3700, 1e9]; // camera-centre ranges over which sky/ground colours blend
let CAMX = 600;
export function setCamX(x) { CAMX = x; }
export function weights() { return zoneWeights(CAMX); }
function zoneWeights(x) {
  // returns [w_world, w_berzah, w_ahiret]
  if (x <= EDGES[1]) return [1, 0, 0];
  if (x <= EDGES[2]) { const k = smooth(invlerp(EDGES[1], EDGES[2], x)); return [1 - k, k, 0]; }
  if (x <= EDGES[3]) return [0, 1, 0];
  if (x <= EDGES[4]) { const k = smooth(invlerp(EDGES[3], EDGES[4], x)); return [0, 1 - k, k]; }
  return [0, 0, 1];
}
const rgb3 = (h) => { const s = h.replace('#', ''); return [parseInt(s.slice(0, 2), 16), parseInt(s.slice(2, 4), 16), parseInt(s.slice(4, 6), 16)]; };
export function zoneMix(x, ca, cb, cc) { const w = zoneWeights(x), a = rgb3(ca), b = rgb3(cb), c = rgb3(cc); return [0, 1, 2].map((k) => a[k] * w[0] + b[k] * w[1] + c[k] * w[2]); }

// ------------------------------------------------------------------ sky: one smooth vertical gradient through the zone's band colours
const SKY_Z = {
  world: ['#3B6F95', '#4A80A2', '#6497AE', '#8AB5BD', '#B8CCC2', '#D7D6C3'],
  // berzah: a soft overcast afternoon (natural daylight, no dusk, no night)
  berzah: ['#8C93A2', '#99A0AC', '#ABAEB6', '#BCBCBE', '#CBC7C1', '#D8D2C8'],
  // âhiret: a warm, soft, even haze where any 'sky' remains (no sun, no clouds, no light source)
  ahiret: ['#D2D6B6', '#D9DBBB', '#DFDFC0', '#E4E1C4', '#E8E2C6', '#EBE3C7'],
};
const SKY_AT = [-1500, -1000, -680, -420, -230, -70]; // world y of each colour stop
export function zcol(x, i) { return zoneMix(x, SKY_Z.world[i], SKY_Z.berzah[i], SKY_Z.ahiret[i]); }
export function drawSkyH(ctx, x0, x1, y0, y1) {
  const g = ctx.createLinearGradient(0, SKY_AT[0], 0, 0);
  for (let i = 0; i < 6; i++) g.addColorStop((SKY_AT[i] - SKY_AT[0]) / -SKY_AT[0], css(zcol(CAMX, i)));
  g.addColorStop(1, css(zcol(CAMX, 5)));
  const p = new Path2D(); p.rect(x0 - 2, y0 - 2, x1 - x0 + 4, y1 - y0 + 4);
  ctx.save(); ctx.fillStyle = g; ctx.fill(p); ctx.restore();
  fillG(ctx, p, 'rgba(0,0,0,0)', { tex: 0.3, kind: 'dabs', scale: 0.9 });
}

// ------------------------------------------------------------------ ground (colour blends with the camera; contours anchored in world x so edges never swim)
const GROUND = {
  world: ['#6E9A55', '#5B864A', '#4A7440'],
  berzah: ['#6E8A5B', '#5E7B4F', '#4E6B45'],
  ahiret: ['#5A9A49', '#4B8A40', '#3D7A37'],
};
const gcol = (i) => css(zoneMix(CAMX, GROUND.world[i], GROUND.berzah[i], GROUND.ahiret[i]));
export const groundTop = (x) => -4 + noise1(x * 0.01, 4) * 5 + noise1(x * 0.12, 15) * 1.2;
export function drawGroundH(ctx, x0, x1) {
  const xa = Math.floor((x0 - 40) / 8) * 8, xb = x1 + 48;
  const band = (yf) => { const pts = []; for (let x = xa; x <= xb; x += 8) pts.push([x, yf(x)]); pts.push([xb, 4200], [xa, 4200]); return toPath(pts); };
  fillG(ctx, band(groundTop), gcol(0), { tex: 0.5, kind: 'dabs', scale: 0.7 });
  fillG(ctx, band((x) => 70 + noise1(x * 0.008, 7) * 10 + noise1(x * 0.1, 17) * 1.5), gcol(1), { tex: 0.5, kind: 'dabs', scale: 0.7 });
  fillG(ctx, band((x) => 230 + noise1(x * 0.006, 9) * 14 + noise1(x * 0.09, 19) * 1.5), gcol(2), { tex: 0.5, kind: 'dabs', scale: 0.7 });
}
function farHills(ctx, x0, x1, base, amp, seed, col, alpha) {
  if (alpha <= 0.01) return;
  const xa = Math.floor((x0 - 60) / 8) * 8, xb = x1 + 68, pts = [];
  for (let x = xa; x <= xb; x += 8) pts.push([x, base - (fbm1(x * 0.002, seed, 3) * 0.5 + 0.5) * amp + noise1(x * 0.11, seed + 3) * 1.2]);
  pts.push([xb, 0], [xa, 0]);
  fillG(ctx, toPath(pts), col, { tex: 0.35, kind: 'dabs', scale: 0.7, alpha });
}
// a static layer painted once into an offscreen sprite (world px), then blitted
function layer(ctx, key, X0, Y0, w, h, paint) {
  const spr = sprite(key, w, h, (g) => { g.translate(-X0, -Y0); paint(g); });
  ctx.drawImage(spr, X0, Y0);
}
const blob = (g, x, y, rx, ry, col, seed, o = {}) => fillG(g, rough(ellipsePts(x, y, rx, ry, o.n || 0, o.rot || 0), { amp: o.amp ?? 0.6, seed }), col, { tex: o.tex ?? 0.3, dir: o.dir ?? 0, scale: o.scale ?? 0.35, alpha: o.alpha });
function tuft(g, x, y, h, col, seed, n = 4) {
  const R = rng(seed);
  for (let k = 0; k < n; k++) {
    const c = k - (n - 1) / 2, dx = c * h * 0.14 + (R() - 0.5) * h * 0.1, lean = c * 0.24 + (R() - 0.5) * 0.3, hh = h * (0.6 + R() * 0.45);
    strokeG(g, [[x + dx, y], [x + dx + Math.sin(lean) * hh * 0.45, y - hh * 0.55], [x + dx + Math.sin(lean) * hh, y - hh * Math.cos(lean * 0.6)]], Math.max(1.5, h * 0.1), col, { tex: 0.25, seed: seed + k });
  }
}
function wildFlower(g, x, y, s, col, seed) {
  const R = rng(seed);
  strokeG(g, [[x, y + 9 * s], [x + (R() - 0.5) * 3 * s, y]], 1.5 * s, '#4F6E40', { tex: 0, taper: false });
  const n = 5, rr = 2.5 * s;
  for (let k = 0; k < n; k++) { const a = (k / n) * TAU + R(); blob(g, x + Math.cos(a) * rr, y + Math.sin(a) * rr * 0.8, 2.1 * s, 1.6 * s, col, seed + k, { n: 8, rot: a, amp: 0.2, tex: 0 }); }
  blob(g, x, y, 1.3 * s, 1.3 * s, '#E2B640', seed + 9, { n: 6, amp: 0.1, tex: 0 });
}

// ================================================================== BERZAH: the cemetery
const BZ = ZONE.berzah;
const HILL_X0 = BZ - 720, HILL_X1 = BZ + 680;
const hillE = (x) => smooth(invlerp(BZ - 735, BZ - 520, x)) * smooth(invlerp(BZ + 670, BZ + 470, x));
// a gentle hillside rising behind the low wall (a little higher on the left); the rows of graves follow its contour
const hillH = (x) => (160 + 26 * (BZ - x) / 700 + 7 * noise1(x * 0.005, 52)) * hillE(x);
const crestY = (x) => groundTop(x) - hillH(x);
const ROWF = [0.74, 0.55, 0.37, 0.19];           // row 0 = back (highest on the slope), row 3 = front (just behind the wall)
const rowY = (r, x) => 8 - hillH(x) * ROWF[r];
const sAt = (y) => 1 + y / 560;                  // gentle perspective: farther up the slope = a little smaller
const ROWX = [[BZ - 560, BZ + 480], [BZ - 605, BZ + 525], [BZ - 645, BZ + 565], [BZ - 680, BZ + 600]];
const KEEP = [[BZ - 160, BZ + 130], [BZ - 104, BZ + 84], [BZ - 104, BZ + 84], [BZ - 104, BZ + 84]]; // the visitors' aisle keeps the fresh grave in view
const NROW = ROWF.length;
const WALL = { y: 12, h: 24, x0: BZ - 690, x1: BZ + 662, gap: [BZ - 150, BZ + 120] };

// the fresh grave (back row, centre): a low mound of new brown earth with plain temporary wooden markers
const FRESH = (() => {
  const hx = BZ - 115, fx = BZ + 85, hy = rowY(0, hx), fy = rowY(0, fx) + 4, s = sAt((hy + fy) / 2);
  return { hx, fx, hy, fy, s, mh: 24 * s, a: hx, b: fx, fresh: true, seed: 4999 };
})();
const moundTop = (G, x) => { const u = clamp((x - G.a) / (G.b - G.a)); return lerp(G.hy, G.fy, u) + 1 - G.mh * Math.pow(Math.sin(Math.PI * u), 0.55); };
// where the deeds' small lights rest: low on top of the fresh mound (between the markers, never in front of a stone face)
export const GRAVE_REST = [-28, -70, 12, 52].map((dx) => [BZ + dx, Math.round(moundTop(FRESH, BZ + dx) - 5)]);
// kept for world3.js: the triptych's travelling light lands at [GRAVE[0], GRAVE[1] - 110] = just above the fresh mound
export const GRAVE = [BZ - 28, Math.round(moundTop(FRESH, BZ - 28) - 6 + 110)];

// ---- stones
const MARBLE = ['#C4BDAA', '#BCB6A4', '#CBC4B1', '#B6B0A0', '#C7C0AD', '#BFBAAC'];
function stoneShape(type, h, w) {
  // local coords: base centre at (0,0), up is -y. Returns { body, fin, finType }
  const bt = w * 0.9;
  if (type === 'sarik' || type === 'kavuk' || type === 'fes') {
    // finial size follows the stone's width (a wrapped turban is always wider than tall)
    const th = type === 'kavuk' ? w * 1.25 : type === 'sarik' ? w * 0.92 : w * 0.55, nk = w * 0.22;
    const hb = h - th - nk, yb = -hb - nk;
    const body = [[-w / 2, 3], [-bt / 2, -hb + w * 0.1], [-bt * 0.36, -hb], [-w * 0.24, -hb], [-w * 0.22, yb], [w * 0.22, yb], [w * 0.24, -hb], [bt * 0.36, -hb], [bt / 2, -hb + w * 0.1], [w / 2, 3]];
    let fin;
    if (type === 'sarik') { const tw = w * 1.55; fin = crPts([[-tw * 0.34, yb + 2], [-tw * 0.5, yb - th * 0.36], [-tw * 0.4, yb - th * 0.8], [0, yb - th], [tw * 0.4, yb - th * 0.8], [tw * 0.5, yb - th * 0.36], [tw * 0.34, yb + 2]], true, 5); }
    else if (type === 'kavuk') fin = crPts([[-w * 0.34, yb + 2], [-w * 0.42, yb - th * 0.5], [-w * 0.47, yb - th * 0.86], [-w * 0.2, yb - th], [w * 0.2, yb - th], [w * 0.47, yb - th * 0.86], [w * 0.42, yb - th * 0.5], [w * 0.34, yb + 2]], true, 4);
    else fin = [[-w * 0.31, yb + 2], [-w * 0.26, yb - th], [w * 0.26, yb - th], [w * 0.31, yb + 2]];
    return { body, fin, finType: type, yb, th, hb };
  }
  let body;
  if (type === 'sivri') { const hb = h * 0.8; body = [[-w / 2, 3], ...bezPts([[[-bt / 2, -hb], [-bt / 2, -hb - (h - hb) * 0.55], [-bt * 0.12, -h + (h - hb) * 0.12], [0, -h]], [[0, -h], [bt * 0.12, -h + (h - hb) * 0.12], [bt / 2, -hb - (h - hb) * 0.55], [bt / 2, -hb]]], 6), [w / 2, 3]]; return { body, hb }; }
  if (type === 'yuvarlak') { const hb = h - bt * 0.5; body = [[-w / 2, 3]]; for (let i = 0; i <= 10; i++) { const a = Math.PI + (i / 10) * Math.PI; body.push([Math.cos(a) * bt / 2, -hb + Math.sin(a) * bt * 0.5]); } body.push([w / 2, 3]); return { body, hb }; }
  // 'kirma': straight top with chamfered corners
  const hb = h - bt * 0.22; body = [[-w / 2, 3], [-bt / 2, -hb], [-bt * 0.3, -h], [bt * 0.3, -h], [bt / 2, -hb], [w / 2, 3]]; return { body, hb };
}
function stone(g, x, y, h, w, type, lean, seed, panel = true) {
  const R = rng(seed);
  const base = MARBLE[Math.floor(R() * MARBLE.length)];
  const shadeC = css(mix(base, '#666359', 0.36)), lightC = css(mix(base, '#FFFCF2', 0.4)), lineC = css(mix(base, '#5E5A52', 0.45));
  // soft contact smudge on the ground (ambient, not a cast shadow)
  blob(g, x + w * 0.08, y + 2, w * 0.75, 4 + w * 0.06, '#4E6044', seed + 90, { tex: 0, alpha: 0.32, amp: 0.8 });
  g.save(); g.translate(x, y); g.rotate(lean);
  const S = stoneShape(type, h, w);
  const body = rough(S.body, { amp: 0.7, seed });
  fillG(g, body, base, { tex: 0.42, dir: Math.PI / 2, scale: 0.3 });
  g.save(); g.clip(body);
  // soft shade on the right, a lighter edge on the left (overcast: gentle)
  fillG(g, rough([[w * 0.2, 6], [w * 0.2, -h * 1.1], [w, -h * 1.1], [w, 6]], { amp: 0.6, seed: seed + 1 }), shadeC, { tex: 0.3, dir: Math.PI / 2, scale: 0.3, alpha: 0.85 });
  fillG(g, rough([[-w, 6], [-w, -h * 1.1], [-w * 0.36, -h * 1.1], [-w * 0.36, 6]], { amp: 0.5, seed: seed + 2 }), lightC, { tex: 0.2, dir: Math.PI / 2, scale: 0.3, alpha: 0.45 });
  fillG(g, rough([[-w, 6], [-w, -h * 0.11], [w, -h * 0.13], [w, 6]], { amp: 1.2, seed: seed + 3 }), '#9A927E', { tex: 0.3, alpha: 0.4 });
  // weathering: a few vertical stains from the top, lichen (green-grey, a little ochre) mostly low and at the edges
  for (let i = 0; i < 2; i++) { const sx = (R() - 0.5) * w * 0.6; strokeG(g, [[sx, -S.hb], [sx + (R() - 0.5) * 2, -S.hb * (0.45 + R() * 0.3)]], 2 + R() * 3, '#9C968A', { tex: 0.2, taper: true, alpha: 0.3 }); }
  const nl = 3 + Math.floor(R() * 5);
  for (let i = 0; i < nl; i++) {
    const ly = -S.hb * (R() < 0.6 ? R() * 0.3 : R()), lx = (R() < 0.5 ? -1 : 1) * w * (0.2 + R() * 0.3);
    blob(g, lx, ly, 2 + R() * 4.5, 1.6 + R() * 3, R() < 0.75 ? (R() < 0.5 ? '#A1A78B' : '#8E967C') : '#B9A270', seed + 10 + i, { amp: 0.6, tex: 0.1, alpha: 0.55 });
  }
  // a plain recessed panel with a few faint, broken, illegible grooves (no letters, no emblems)
  if (panel && h > 90) {
    const pw = w * 0.32, pt = -S.hb + w * 0.32, pb = -S.hb * 0.3;
    const pp = [[-pw, pb], [-pw, pt + pw * 0.9], [-pw * 0.55, pt + pw * 0.25], [0, pt], [pw * 0.55, pt + pw * 0.25], [pw, pt + pw * 0.9], [pw, pb], [-pw, pb]];
    strokeG(g, pp, 1.6, lineC, { tex: 0, taper: false, alpha: 0.42 });
    const nr = 2 + Math.floor(R() * 2);
    for (let k = 0; k < nr; k++) { const yy = lerp(pt + pw * 1.4, pb - 6, (k + 0.5) / nr); let xx = -pw * 0.7; while (xx < pw * 0.6) { const L = 3 + R() * 6; strokeG(g, [[xx, yy], [Math.min(xx + L, pw * 0.7), yy + (R() - 0.5)]], 1.2, lineC, { tex: 0, taper: false, alpha: 0.2 }); xx += L + 2 + R() * 3; } }
  }
  g.restore();
  // finial: a plain carved turban (wrapped sarık), a tall kavuk with a wound band, or a fez — simple shapes only
  if (S.fin) {
    const fin = rough(S.fin, { amp: 0.6, seed: seed + 30 });
    const fc = css(mix(base, '#FFFCF2', 0.15));
    fillG(g, fin, fc, { tex: 0.35, dir: 0.4, scale: 0.3 });
    g.save(); g.clip(fin);
    fillG(g, rough([[w * 0.12, S.yb + 4], [w * 0.12, S.yb - S.th - 4], [w, S.yb - S.th - 4], [w, S.yb + 4]], { amp: 0.5, seed: seed + 31 }), shadeC, { tex: 0.2, alpha: 0.6 });
    if (S.finType === 'sarik') for (let k = 0; k < 4; k++) { const yy = S.yb - S.th * (0.05 + k * 0.24); strokeG(g, [[-w * 0.8, yy + S.th * 0.05], [-w * 0.15, yy - S.th * 0.16], [w * 0.8, yy - S.th * 0.42]], 1.6, lineC, { tex: 0, taper: true, alpha: 0.5 }); }
    else if (S.finType === 'kavuk') {
      const by = S.yb - S.th * 0.05, bh = S.th * 0.34;
      fillG(g, rough(rectPts(-w * 0.56, by - bh, w * 1.12, bh + 2, bh * 0.45), { amp: 0.5, seed: seed + 32 }), css(mix(base, '#FFFCF2', 0.25)), { tex: 0.2, alpha: 0.9 });
      for (let k = 0; k < 3; k++) { const xx = -w * 0.3 + k * w * 0.26; strokeG(g, [[xx, by + 1], [xx + w * 0.2, by - bh]], 1.3, lineC, { tex: 0, taper: true, alpha: 0.4 }); }
      strokeG(g, [[-w * 0.12, by - bh - 2], [-w * 0.14, S.yb - S.th * 0.92]], 1.2, lineC, { tex: 0, taper: true, alpha: 0.3 });
      strokeG(g, [[w * 0.14, by - bh - 2], [w * 0.16, S.yb - S.th * 0.92]], 1.2, lineC, { tex: 0, taper: true, alpha: 0.3 });
    } else strokeG(g, [[-w * 0.27, S.yb - S.th * 0.78], [w * 0.27, S.yb - S.th * 0.78]], 1.2, lineC, { tex: 0, taper: false, alpha: 0.3 });
    g.restore();
  }
  g.restore();
}
function plank(g, x, y, h, w, lean, seed) {
  // a plain temporary wooden marker of a new grave (no crossbar, no writing)
  g.save(); g.translate(x, y); g.rotate(lean);
  const pts = [[-w / 2, 3], [-w / 2, -h + w * 0.45], [-w * 0.3, -h + w * 0.1], [0, -h], [w * 0.3, -h + w * 0.1], [w / 2, -h + w * 0.45], [w / 2, 3]];
  const p = rough(pts, { amp: 0.5, seed });
  fillG(g, p, '#9A7E5C', { tex: 0.5, dir: Math.PI / 2, scale: 0.28 });
  g.save(); g.clip(p);
  fillG(g, rough([[w * 0.18, 6], [w * 0.18, -h - 4], [w, -h - 4], [w, 6]], { amp: 0.4, seed: seed + 1 }), '#7C6246', { tex: 0.3, alpha: 0.75 });
  const R = rng(seed); for (let k = 0; k < 3; k++) { const xx = (R() - 0.6) * w * 0.6; strokeG(g, [[xx, -2], [xx + (R() - 0.5) * 2, -h * (0.6 + R() * 0.3)]], 1.1, '#6A523A', { tex: 0, taper: true, alpha: 0.5 }); }
  g.restore(); g.restore();
}

// ---- graves
function makeGrave(R, hx, L, r, yf = (x) => rowY(r, x)) {
  const hy = yf(hx) + (R() - 0.5) * 8, fx = hx + L, fy = yf(fx) + 3 + (R() - 0.5) * 4;
  const s = sAt((hy + fy) / 2);
  const turb = R() < 0.56;
  const type = turb ? ['sarik', 'kavuk', 'fes', 'sarik', 'kavuk'][Math.floor(R() * 5)] : ['sivri', 'yuvarlak', 'sivri', 'kirma'][Math.floor(R() * 4)];
  const h = (turb ? 180 + R() * 95 : 140 + R() * 95) * s, w = (32 + R() * 20) * s;
  const lean = R() < 0.32 ? (R() < 0.5 ? -1 : 1) * (0.04 + R() * 0.07) : (R() - 0.5) * 0.025;
  const foot = { h: (52 + R() * 38) * s, w: w * (0.78 + R() * 0.2), lean: R() < 0.3 ? (R() - 0.5) * 0.16 : (R() - 0.5) * 0.02, type: R() < 0.55 ? 'sivri' : (R() < 0.5 ? 'yuvarlak' : 'kirma') };
  return { hx, hy, fx, fy, s, head: { h, w, type, lean }, foot, border: R() < 0.36, mh: (15 + R() * 7) * s, a: hx, b: fx, seed: 5000 + Math.floor(R() * 90000), flowers: R() };
}
// distant graves along the crest, behind the back row (partly hidden by it); nothing directly behind the resting lights
const CREST_Y = (x) => crestY(x) + 18;
const CREST = (() => {
  const R = rng(4780), out = [];
  let x = BZ - 560 + R() * 30;
  while (x < BZ + 470) {
    const s = sAt(CREST_Y(x)), L = (175 + R() * 45) * s, m = 30 * s;
    if (x + L + m > BZ - 112 && x - m < BZ + 92) { x = BZ + 92 + m + R() * 20; continue; }
    out.push(makeGrave(R, x, L, 0, CREST_Y));
    x += L + (10 + R() * 70) * s;
  }
  return out;
})();
const GRAVES = (() => {
  const rows = [];
  for (let r = 0; r < NROW; r++) {
    const R = rng(4700 + r * 37), out = [];
    let x = ROWX[r][0] + R() * 40;
    while (x < ROWX[r][1]) {
      const s = sAt(rowY(r, x)), L = (180 + R() * 50) * s, m = 34 * s;
      if (x + L > ROWX[r][1]) break;
      const k = KEEP[r];
      if (x + L + m > k[0] && x - m < k[1]) { x = k[1] + m + R() * 30; continue; }
      if (R() < 0.08) { x += (70 + R() * 60) * s; continue; }   // an empty plot
      out.push(makeGrave(R, x, L, r));
      x += L + (16 + R() * 92) * s;
    }
    if (r === 0) out.push(FRESH);
    rows.push(out);
  }
  return rows;
})();
function moundPts(G, lift = 0) {
  const pts = [];
  for (let i = 0; i <= 18; i++) { const x = lerp(G.a, G.b, i / 18); pts.push([x, moundTop(G, x) + lift]); }
  return pts;
}
function grave(g, G) {
  const R = rng(G.seed), s = G.s;
  blob(g, (G.a + G.b) / 2, (G.hy + G.fy) / 2 + 3 * s, (G.b - G.a) * 0.56, 6 * s, '#4E6044', G.seed + 1, { tex: 0, alpha: 0.3, amp: 1 });
  const top = moundPts(G), shape = [...top, [G.b, G.fy + 4 * s], [G.a, G.hy + 4 * s]];
  if (G.fresh) {
    fillG(g, rough(shape, { amp: 1, seed: G.seed }), '#795A3F', { tex: 0.5, dir: 0, scale: 0.35 });
    fillG(g, rough([...top, ...moundPts(G, 7 * s).reverse()], { amp: 0.8, seed: G.seed + 2 }), '#93704F', { tex: 0.4, dir: 0, scale: 0.35, alpha: 0.9 });
    for (let i = 0; i < 22; i++) { const x = lerp(G.a + 10, G.b - 10, R()), y = lerp(moundTop(G, x) + 3, G.hy + 2, R() * 0.8); blob(g, x, y, (1.8 + R() * 2.4) * s, (1.3 + R() * 1.4) * s, R() < 0.6 ? '#5F4530' : '#A6845F', G.seed + 10 + i, { tex: 0, amp: 0.3 }); }
    for (let i = 0; i < 5; i++) { const x = lerp(G.a + 6, G.b - 6, R()); blob(g, x, moundTop(G, x) + (4 + R() * 10) * s, 1.6 * s, 1.2 * s, '#C9BFA6', G.seed + 40 + i, { tex: 0, amp: 0.2 }); }
    plank(g, G.hx, G.hy + 2, 104 * s, 30 * s, -0.025, G.seed + 50);
    plank(g, G.fx, G.fy + 2, 60 * s, 24 * s, 0.03, G.seed + 51);
    tuft(g, G.a - 6 * s, G.hy + 4, 12 * s, '#5E7C4C', G.seed + 60, 3);
    tuft(g, G.b + 8 * s, G.fy + 4, 11 * s, '#6E8C58', G.seed + 61, 3);
    return;
  }
  // a low grassy mound ("bir karış") with a lighter top and small wild flowers
  fillG(g, rough(shape, { amp: 1, seed: G.seed }), '#557343', { tex: 0.45, dir: 0, scale: 0.35 });
  fillG(g, rough([...top, ...moundPts(G, 7 * s).reverse()], { amp: 0.8, seed: G.seed + 2 }), '#8DAA69', { tex: 0.4, dir: 0, scale: 0.35, alpha: 0.9 });
  strokeG(g, [[G.a, G.hy + 3 * s], [G.b, G.fy + 3 * s]], 3 * s, '#465C3A', { tex: 0, taper: true, alpha: 0.6 });
  // stones: a slender şâhide at the head, a smaller plain footstone at the feet
  stone(g, G.hx, G.hy, G.head.h, G.head.w, G.head.type, G.head.lean, G.seed + 100, true);
  stone(g, G.fx, G.fy, G.foot.h, G.foot.w, G.foot.type, G.foot.lean, G.seed + 200, false);
  if (G.border) {
    const ch = 10 * s, y0 = G.hy + 5 * s, y1 = G.fy + 5 * s;
    const curb = rough([[G.a - 6 * s, y0], [G.a - 6 * s, y0 - ch], [G.b + 6 * s, y1 - ch], [G.b + 6 * s, y1]], { amp: 0.6, seed: G.seed + 300 });
    fillG(g, curb, '#B8B1A1', { tex: 0.35, dir: 0, scale: 0.3 });
    strokeG(g, [[G.a - 5 * s, y0 - ch + 1.5], [G.b + 5 * s, y1 - ch + 1.5]], 2.6 * s, '#D0C9B8', { tex: 0, taper: false, alpha: 0.8 });
    for (let i = 0; i < 4; i++) { const x = lerp(G.a, G.b, R()); blob(g, x, lerp(y0, y1, invlerp(G.a, G.b, x)) - ch * 0.4, 3 * s, 1.6 * s, '#9AA084', G.seed + 310 + i, { tex: 0, alpha: 0.6 }); }
  }
  // grass and wild flowers: on the mound and at the stone bases
  const nT = 4 + Math.floor(R() * 4);
  for (let i = 0; i < nT; i++) { const x = lerp(G.a + 8, G.b - 8, R()); tuft(g, x, moundTop(G, x) + 4 * s, (8 + R() * 9) * s, R() < 0.5 ? '#56744A' : '#7A9860', G.seed + 400 + i, 3); }
  tuft(g, G.hx - G.head.w * 0.55, G.hy + 3, (11 + R() * 8) * s, '#5A784A', G.seed + 420, 4);
  tuft(g, G.hx + G.head.w * 0.6, G.hy + 3, (9 + R() * 7) * s, '#6E8C58', G.seed + 421, 3);
  tuft(g, G.fx + G.foot.w * 0.6, G.fy + 3, (9 + R() * 7) * s, '#5A784A', G.seed + 422, 3);
  const nF = Math.floor(G.flowers * 5);
  const FC = ['#F2EEE2', '#EDE6D2', '#E7C95A', '#BBA6CB', '#E3B8B2'];
  for (let i = 0; i < nF; i++) { const x = lerp(G.a + 12, G.b - 12, R()); wildFlower(g, x, moundTop(G, x) + (3 + R() * 6) * s, 0.9 * s, FC[Math.floor(R() * FC.length)], G.seed + 500 + i); }
}
function rowGrass(g, r, seed) {
  const R = rng(seed), FC = ['#F2EEE2', '#E7C95A', '#BBA6CB', '#F2EEE2', '#E3B8B2'];
  const ext = r < 0 ? [BZ - 580, BZ + 480] : ROWX[r], yf = r < 0 ? CREST_Y : (x) => rowY(r, x);
  for (let x = ext[0] - 60; x < ext[1] + 60; x += 14) {
    const y = yf(x) + 4 + R() * 9, s = sAt(y), p = R(), q = R(), c = R(), h = (9 + R() * 12) * s;
    const nearRest = r === 0 && x > FRESH.a - 10 && x < FRESH.b + 10;
    if (p < 0.5) tuft(g, x + (q - 0.5) * 10, y, nearRest ? Math.min(h, 8) : h, c < 0.4 ? '#56744A' : c < 0.75 ? '#6C8A56' : '#7E9A62', seed + 7 * Math.round(x), 3);
    if (q < 0.16 && !nearRest) wildFlower(g, x + (p - 0.5) * 12, y - 2, 0.9 * s, FC[Math.floor(c * FC.length)], seed + 3 * Math.round(x));
  }
}
function cypress(g, x, y, h, seed) {
  const R = rng(seed), w = h * (0.1 + R() * 0.025);
  const at = (P) => P.map(([px, py]) => [x + px * w, y + py * h]);
  strokeG(g, [[x, y + 2], [x + 1, y - h * 0.06]], w * 0.14, '#4B3D30', { tex: 0.3, taper: false });
  fillG(g, rough(crPts(at([[0, -1], [0.2, -0.93], [0.36, -0.8], [0.47, -0.6], [0.5, -0.38], [0.45, -0.17], [0.3, -0.04], [-0.3, -0.04], [-0.45, -0.17], [-0.5, -0.38], [-0.47, -0.6], [-0.36, -0.8], [-0.2, -0.93]]), true, 6), { amp: 3.2, freq: 0.07, seed }), '#2D4B3B', { tex: 0.5, dir: Math.PI / 2, scale: 0.35 });
  fillG(g, rough(crPts(at([[0.04, -0.96], [0.3, -0.82], [0.44, -0.6], [0.47, -0.38], [0.42, -0.17], [0.27, -0.05], [0.06, -0.06], [0.12, -0.42]]), true, 6), { amp: 2.6, freq: 0.07, seed: seed + 1 }), '#223B2F', { tex: 0.4, dir: Math.PI / 2, scale: 0.35 });
  for (let i = 0; i < 10; i++) { const v = 0.1 + R() * 0.8; blob(g, x - w * (0.16 + R() * 0.16) * (1 - Math.abs(v - 0.4)), y - h * v, w * 0.11, h * 0.03, '#3C5E4A', seed + 10 + i, { n: 10, amp: 1, tex: 0.3, alpha: 0.75, dir: Math.PI / 2 }); }
}
const CYPRESS = [[-668, 28, 540], [-560, 14, 760], [-430, 12, 640], [-262, 12, 840], [222, 12, 890], [368, 12, 640], [520, 12, 760], [618, 24, 520]];
function wallSeg(g, xa, xb, seed) {
  const R = rng(seed), yb = WALL.y, h = WALL.h, top = (x) => yb - h + noise1(x * 0.03, seed) * 1.5;
  const body = [[xa, yb + 3]]; for (let x = xa; x <= xb; x += 10) body.push([x, top(x)]); body.push([xb, top(xb)], [xb, yb + 3]);
  fillG(g, rough(body, { amp: 0.8, seed }), '#8C8577', { tex: 0.35, dir: 0, scale: 0.4 });
  const SC = ['#ACA595', '#9F988A', '#B6AF9F', '#A49C8B', '#958E80', '#B0A893'];
  for (let c = 0; c < 2; c++) {
    const y1 = yb + 1 - c * 11.5, y0 = y1 - 11; let x = xa + 1 + (c ? 10 : 0);
    while (x < xb - 5) { const w = 20 + R() * 28, xe = Math.min(x + w, xb - 2); if (xe - x > 6) fillG(g, rough(rectPts(x + 1.4, y0 + 1.2, xe - x - 2.8, y1 - y0 - 2.4, 3.5), { amp: 0.5, seed: seed + Math.round(x) }), SC[Math.floor(R() * SC.length)], { tex: 0.3, dir: 0, scale: 0.3 }); x = xe; }
  }
  const cp = []; for (let x = xa - 3; x <= xb + 3; x += 10) cp.push([x, top(x) - 7]); for (let x = xb + 3; x >= xa - 3; x -= 10) cp.push([x, top(x) + 2]);
  fillG(g, rough(cp, { amp: 0.7, seed: seed + 5 }), '#B5AE9E', { tex: 0.3, dir: 0, scale: 0.35 });
  strokeG(g, [[xa - 2, top(xa) - 6], [xb + 2, top(xb) - 6]], 2.2, '#CAC3B3', { tex: 0, taper: false, alpha: 0.7 });
  for (let i = 0; i < (xb - xa) / 26; i++) { const x = lerp(xa, xb, R()); blob(g, x, top(x) - 6 + R() * 3, 2.5 + R() * 4, 1.4 + R() * 1.5, R() < 0.6 ? '#7F9468' : '#97A07C', seed + 60 + i, { tex: 0, alpha: 0.7 }); }
}
function pier(g, x, seed) {
  const yb = WALL.y + 2, h = 46, w = 30;
  fillG(g, rough(rectPts(x - w / 2, yb - h, w, h), { amp: 0.7, seed }), '#A39C8C', { tex: 0.35, dir: Math.PI / 2, scale: 0.3 });
  fillG(g, rough(rectPts(x + w * 0.15, yb - h, w * 0.35, h), { amp: 0.5, seed: seed + 1 }), '#8E8778', { tex: 0.25, alpha: 0.7 });
  fillG(g, rough(rectPts(x - w / 2 - 4, yb - h - 8, w + 8, 9, 2), { amp: 0.6, seed: seed + 2 }), '#B9B2A2', { tex: 0.3, dir: 0 });
}
// sprite frames (world px)
const CEM_FX = BZ - 790, CEM_FW = 1500;
function paintCemBack(g) {
  CYPRESS.forEach(([dx, off, h], i) => cypress(g, BZ + dx, crestY(BZ + dx) + off, h, 4400 + i * 7));
  // a faint trodden path in the grass from the gap in the wall up to the new grave (visitors' way)
  const pl = [], pr = [];
  for (let i = 0; i <= 12; i++) { const u = i / 12, y = lerp(WALL.y + 2, rowY(0, BZ - 15) + 6, u), hw = lerp(70, 34, u); pl.push([BZ - 18 - hw + noise1(i * 0.7, 4870) * 6, y]); pr.push([BZ - 18 + hw + noise1(i * 0.7, 4871) * 6, y]); }
  fillG(g, rough([...pl, ...pr.reverse()], { amp: 2, seed: 4872 }), '#8E9A64', { tex: 0.45, kind: 'dabs', scale: 0.5, alpha: 0.42 });
  CREST.forEach((G) => grave(g, G));
  rowGrass(g, -1, 4790);
  GRAVES[0].forEach((G) => grave(g, G));
  rowGrass(g, 0, 4800);
}
function paintCemRow(g, r) { GRAVES[r].forEach((G) => grave(g, G)); rowGrass(g, r, 4800 + r * 50); }
function paintCemFront(g) {
  wallSeg(g, WALL.x0, WALL.gap[0] - 15, 4901); wallSeg(g, WALL.gap[1] + 15, WALL.x1, 4902);
  pier(g, WALL.gap[0] - 15, 4903); pier(g, WALL.gap[1] + 15, 4904); pier(g, WALL.x0, 4905); pier(g, WALL.x1, 4906);
  // grass at the foot of the wall and a few low wild flowers in front (kept calm under the subtitle band)
  const R = rng(4950), FC = ['#F2EEE2', '#E7C95A', '#BBA6CB', '#F2EEE2'];
  for (let x = WALL.x0 - 10; x < WALL.x1 + 10; x += 16) { if (R() < 0.6) tuft(g, x + R() * 8, WALL.y + 4 + R() * 4, 10 + R() * 12, R() < 0.5 ? '#56744A' : '#6C8A56', 4960 + Math.round(x), 3); }
  for (let i = 0; i < 46; i++) { const x = lerp(WALL.x0, WALL.x1, R()), y = 70 + R() * 230, s = 1 + y / 900; if (R() < 0.55) tuft(g, x, y, (12 + R() * 12) * s, R() < 0.5 ? '#4E6B44' : '#5F7D50', 5100 + i, 4); else wildFlower(g, x, y, 1.1 * s, FC[Math.floor(R() * FC.length)], 5200 + i); }
}
let HILL_PATH = null;
function hillPath() {
  if (HILL_PATH) return HILL_PATH;
  const pts = [];
  for (let x = HILL_X0; x <= HILL_X1; x += 6) pts.push([x, crestY(x) + noise1(x * 0.09, 57) * 1.4]);
  for (let x = HILL_X1; x >= HILL_X0; x -= 12) pts.push([x, groundTop(x) + 3]);
  return (HILL_PATH = toPath(pts));
}
export function drawCemetery(ctx, cx, t, x0, x1, onRow) {
  if (x1 < cx - 900 || x0 > cx + 900) return;
  // faint far hills (the only part that blends with the camera)
  farHills(ctx, x0, x1, -205, 120, 41, '#9AA0A6', 0.85 * zoneWeights(CAMX)[1]);
  // the hillside (ground colour), then the opaque cemetery layers, back to front
  fillG(ctx, hillPath(), gcol(0), { tex: 0.5, kind: 'dabs', scale: 0.7 });
  layer(ctx, 'w3e10_cem_back', CEM_FX, -1100, CEM_FW, 1140, paintCemBack);
  if (onRow) onRow(0);   // things resting on the back row (the deeds' lights on the fresh grave) are drawn behind the rows in front
  for (let r = 1; r < NROW; r++) {
    layer(ctx, 'w3e10_cem_row' + r, CEM_FX, -500, CEM_FW, 540, (g) => paintCemRow(g, r));
    if (onRow) onRow(r);
  }
  layer(ctx, 'w3e10_cem_front', CEM_FX, -70, CEM_FW, 400, paintCemFront);
}

// ================================================================== ÂHİRET: the garden (Cennet)
const AH = ZONE.ahiret;
const GX0 = AH - 820, GX1 = AH + 1460;   // ≈ 3130 … 5410 (crowns reach ~3065; wide enough for the infographic's garden band)
// low on the bank, in front of the trees and behind the river: where world3.js rests the small lights
export const GARDEN_BANK = { x0: AH - 620, x1: AH + 620, y0: -8, y1: 34 };
export const GARDEN_SPOTS = (() => { const R = rng(6800); return Array.from({ length: 16 }, (_, i) => [AH - 600 + i * 78 + (R() - 0.5) * 50, -8 + R() * 42]); })();
const gE = (x) => smooth(invlerp(GX0, GX0 + 200, x)) * smooth(invlerp(GX1, GX1 - 220, x));
function crownRow(g, x0, x1, topFn, bottom, cols, light, seed, rmin, rmax, opts = {}) {
  // a row of large overlapping tree crowns with leafy (scalloped) rims, filled down to `bottom`
  const R = rng(seed), crowns = [];
  for (let x = x0 + 40; x < x1 - 40;) { const r = lerp(rmin, rmax, R()) * (0.55 + 0.45 * gE(x)), j = (R() - 0.5) * (opts.jit ?? 60); crowns.push([x, topFn(x) + r * 0.88 + j, r, Math.floor(R() * cols.length), R()]); x += r * (0.7 + R() * 0.45); }
  const body = [[x0 - 40, bottom]]; crowns.forEach(([x, y]) => body.push([x, y + 20])); body.push([x1 + 40, bottom]);
  fillG(g, rough(body, { amp: 2, seed }), cols[0], { tex: 0.35, kind: 'dabs', scale: 0.6 });
  crowns.sort((a, b) => a[1] - b[1]);
  crowns.forEach(([x, y, r, ci, q], i) => {
    const RC = rng(seed + 31 * i), P = new Path2D();
    toPath(roughen(ellipsePts(x, y, r, r * 0.86, 0), { amp: 3, freq: 0.045, seed: seed + 10 + i }), true, P);
    // leaf clusters bulging from the upper rim
    for (let k = 0; k < 9; k++) { const a = Math.PI * (1.05 + RC() * 0.9), rr = r * (0.22 + RC() * 0.14); toPath(roughen(ellipsePts(x + Math.cos(a) * r * 0.86, y + Math.sin(a) * r * 0.76, rr, rr * 0.86, 0), { amp: 1.6, seed: seed + 500 + i * 13 + k }), true, P); }
    fillG(g, P, cols[ci], { tex: 0.38, kind: 'dabs', scale: 0.55 });
    // soft lighter clusters on the upper part (even, sourceless light: low contrast)
    for (let k = 0; k < 26; k++) { const a = Math.PI * (1.05 + RC() * 0.9), d = r * Math.sqrt(RC()) * 0.85; blob(g, x + Math.cos(a) * d, y + Math.sin(a) * d * 0.8, r * (0.06 + RC() * 0.04), r * 0.028, light, seed + 900 + i * 31 + k, { n: 10, rot: RC() * TAU, amp: 0.6, tex: 0.2, alpha: 0.45 + q * 0.2 }); }
    // darker leaf hollows low in the crown
    for (let k = 0; k < 14; k++) { const a = Math.PI * (0.1 + RC() * 0.8), d = r * Math.sqrt(RC()) * 0.8; blob(g, x + Math.cos(a) * d, y + Math.sin(a) * d * 0.7, r * (0.06 + RC() * 0.04), r * 0.03, opts.dark || '#1A3B28', seed + 1300 + i * 17 + k, { n: 10, rot: RC() * TAU, amp: 0.6, tex: 0.2, alpha: 0.5 }); }
  });
}
function paintGarFar(g) {
  // the garden is enclosed by deep, overlapping canopies that rise toward the top of the frame (koyu yeşil, 55:64)
  const topFar = (x) => lerp(-260, -960 + 40 * noise1(x * 0.004, 63), gE(x));
  crownRow(g, GX0, GX1, topFar, -140, ['#3A654F', '#3E6B54', '#355F4A', '#43705A'], '#58856C', 6101, 120, 190, { jit: 50, dark: '#2C5240' });
  // trunks of the back row (deep shade between canopy and floor)
  const R = rng(6150);
  for (let i = 0; i < 20; i++) { const x = lerp(GX0 + 120, GX1 - 120, (i + R()) / 20); strokeG(g, [[x, -190], [x + (R() - 0.5) * 10, -460]], 14 + R() * 10, '#33372A', { tex: 0.3, taper: false, dir: Math.PI / 2 }); }
  const topBack = (x) => lerp(-220, -830 + 50 * noise1(x * 0.005, 64), gE(x));
  crownRow(g, GX0 + 30, GX1 - 30, topBack, -250, ['#22472F', '#265038', '#1F422C', '#2A583F'], '#3C704D', 6201, 105, 170, { jit: 70 });
}
let FLOOR = null;
function floorPaths() {
  if (FLOOR) return FLOOR;
  const band = (h) => { const pts = []; for (let x = GX0; x <= GX1; x += 8) pts.push([x, groundTop(x) - h * gE(x) + noise1(x * 0.07, 66 + h) * 2]); for (let x = GX1; x >= GX0; x -= 16) pts.push([x, groundTop(x) + 3]); return toPath(pts); };
  return (FLOOR = [band(215), band(112), band(40)]);
}
function drawFloor(ctx) {
  // the shaded garden floor beneath the trees (soft, even shade; no cast shadows); its front blends into the bank
  const [a, b, c] = floorPaths();
  fillG(ctx, a, '#2D5835', { tex: 0.45, kind: 'dabs', scale: 0.6 });
  fillG(ctx, b, '#36673A', { tex: 0.45, kind: 'dabs', scale: 0.6 });
  fillG(ctx, c, css(mix(zoneMix(CAMX, GROUND.world[0], GROUND.berzah[0], GROUND.ahiret[0]), '#3B743B', 0.35)), { tex: 0.45, kind: 'dabs', scale: 0.6 });
}
function kosk(g, x, y, s, seed) {
  // "gurefun min fevkıhâ gurefun mebniyye" (39:20): chambers built one above another — two tiers of arcades; faint gold and
  // silver brick courses, restrained (no glitter, no domes, no ornament)
  const wall = '#F0E9D7', wallS = '#DAD0B8', frame = '#E3D4B0', open = '#9D896A', openD = '#86735A', sill = '#CDBB97', pil = '#F6F0E1';
  const tier = (yb, w, h, k, n) => {
    const L = x - w / 2;
    fillG(g, rough(rectPts(L - 10 * s, yb - 16 * s, w + 20 * s, 18 * s), { amp: 0.8, seed: seed + k * 20 }), wallS, { tex: 0.3, dir: 0, scale: 0.35 });
    const body = rough(rectPts(L, yb - h, w, h - 14 * s), { amp: 1, seed: seed + 1 + k * 20 });
    fillG(g, body, wall, { tex: 0.35, dir: 0, scale: 0.4 });
    g.save(); g.clip(body);
    for (let r = 0; r * 15 * s < h; r++) { const yy = yb - 20 * s - r * 15 * s; strokeG(g, [[L, yy], [L + w, yy]], 4.5 * s, r % 2 ? '#E4CD93' : '#D3D8DB', { tex: 0.2, taper: false, alpha: 0.38 }); }
    fillG(g, rough(rectPts(L + w * 0.8, yb - h, w * 0.2, h), { amp: 0.8, seed: seed + 2 + k * 20 }), wallS, { tex: 0.25, alpha: 0.4 });
    g.restore();
    for (let i = 0; i < n; i++) {
      const cx = L + (i + 0.5) * (w / n), hw = (w / n) * 0.3, top = yb - h * 0.82, spring = yb - h * 0.55, bot = yb - 15 * s;
      const arch = (e) => [[cx - hw - e, bot], [cx - hw - e, spring], ...bezPts([[[cx - hw - e, spring], [cx - hw - e, spring - (spring - top) * 0.62], [cx - (hw + e) * 0.25, top - e * 0.6 + 4 * s], [cx, top - e * 1.1]], [[cx, top - e * 1.1], [cx + (hw + e) * 0.25, top - e * 0.6 + 4 * s], [cx + hw + e, spring - (spring - top) * 0.62], [cx + hw + e, spring]]], 6), [cx + hw + e, bot]];
      if (i > 0) fillG(g, rough(rectPts(L + i * (w / n) - 5 * s, yb - h + 6 * s, 10 * s, h - 20 * s), { amp: 0.5, seed: seed + 20 + i + k * 9 }), pil, { tex: 0.2, dir: Math.PI / 2, alpha: 0.85 });
      fillG(g, rough(arch(4 * s), { amp: 0.6, seed: seed + 30 + i + k * 9 }), frame, { tex: 0.3, dir: Math.PI / 2, scale: 0.3 });
      const op = rough(arch(0), { amp: 0.5, seed: seed + 50 + i + k * 9 });
      fillG(g, op, open, { tex: 0.25, dir: Math.PI / 2, scale: 0.3 });
      g.save(); g.clip(op);
      // the vault in soft shade, the inner wall a little lighter low down, a pale sill (depth without a light source)
      fillG(g, rough(rectPts(cx - hw - 4, top - 12, hw * 2 + 8, (spring - top) + 22 * s), { amp: 0.5, seed: seed + 70 + i }), openD, { tex: 0.2, alpha: 0.75 });
      fillG(g, rough(rectPts(cx - hw - 4, bot - 9 * s, hw * 2 + 8, 12 * s), { amp: 0.4, seed: seed + 80 + i }), sill, { tex: 0.2, alpha: 0.9 });
      g.restore();
    }
    fillG(g, rough(rectPts(L - 9 * s, yb - h - 11 * s, w + 18 * s, 14 * s), { amp: 0.8, seed: seed + 90 + k }), '#E6DABB', { tex: 0.3, dir: 0, scale: 0.35 });
    strokeG(g, [[L - 6 * s, yb - h + 4 * s], [L + w + 6 * s, yb - h + 4 * s]], 3 * s, wallS, { tex: 0, taper: false, alpha: 0.8 });
  };
  tier(y, 430 * s, 200 * s, 0, 5);
  tier(y - 214 * s, 312 * s, 160 * s, 1, 4);
  // a low parapet finishing the upper tier
  fillG(g, rough(rectPts(x - 150 * s, y - 214 * s - 160 * s - 26 * s, 300 * s, 16 * s), { amp: 0.7, seed: seed + 99 }), '#EDE4CF', { tex: 0.3, dir: 0, scale: 0.35 });
}
function pomegranate(g, x, y, r, seed, rot = 0) {
  // a single hanging pomegranate (55:68): short stalk above, the crown (calyx) pointing down at its lower end; leathery deep red
  // with a soft pink-red light (sourceless), slightly angular, not glossy
  g.save(); g.translate(x, y); g.rotate(rot);
  strokeG(g, [[1.5, -r - 9], [0, -r * 0.8]], Math.max(2, r * 0.14), '#4F3B2C', { tex: 0, taper: false });
  const R = rng(seed), pts = [];
  for (let i = 0; i < 6; i++) { const a = (i / 6) * TAU - Math.PI / 2 + 0.3; pts.push([Math.cos(a) * r * (0.98 + R() * 0.05), Math.sin(a) * r * 0.95]); }
  const body = rough(crPts(pts, true, 5), { amp: 0.5, seed });
  fillG(g, body, '#7A1E28', { tex: 0.3, dir: 0.5, scale: 0.25 });
  g.save(); g.clip(body);
  blob(g, -r * 0.08, -r * 0.1, r * 0.86, r * 0.8, '#A8303A', seed + 1, { amp: 0.5, tex: 0.3, dir: 0.5, scale: 0.25 });
  blob(g, r * 0.3, -r * 0.05, r * 0.4, r * 0.5, '#B5513A', seed + 6, { amp: 0.4, tex: 0.2, alpha: 0.55 });
  blob(g, -r * 0.24, -r * 0.28, r * 0.46, r * 0.38, '#C4473F', seed + 2, { amp: 0.4, tex: 0.25, alpha: 0.9 });
  blob(g, -r * 0.34, -r * 0.4, r * 0.2, r * 0.13, '#E5917F', seed + 3, { amp: 0.2, tex: 0, alpha: 0.8, rot: -0.6, n: 12 });
  g.restore();
  // the crown: a short neck and five pointed sepals
  const cy = r * 0.86, cw = r * 0.26;
  fillG(g, rough([[-cw, cy - r * 0.06], [-cw * 0.9, cy + r * 0.16], [cw * 0.9, cy + r * 0.16], [cw, cy - r * 0.06]], { amp: 0.25, seed: seed + 4 }), '#7D2529', { tex: 0 });
  for (let k = 0; k < 5; k++) { const bx = (k - 2) * cw * 0.46, a = Math.PI / 2 + (k - 2) * 0.38, L = r * (k === 2 ? 0.34 : 0.3); fillG(g, rough([[bx - r * 0.075, cy + r * 0.13], [bx + Math.cos(a) * L, cy + r * 0.13 + Math.sin(a) * L], [bx + r * 0.075, cy + r * 0.13]], { amp: 0.15, seed: seed + 5 + k }), k % 2 ? '#94322F' : '#6E2027', { tex: 0 }); }
  g.restore();
}
function pomTree(g, x, y, s, seed) {
  const R = rng(seed);
  // trunk dividing into limbs
  strokeG(g, crPts([[x, y + 2], [x - 4 * s, y - 70 * s], [x + 3 * s, y - 135 * s]], false, 6), (u) => lerp(26, 17, u) * s, '#6C5341', { tex: 0.45, taper: false, dir: -Math.PI / 2 });
  strokeG(g, crPts([[x + 6 * s, y + 2], [x + 3 * s, y - 70 * s], [x + 8 * s, y - 130 * s]], false, 6), (u) => lerp(9, 5, u) * s, '#54402F', { tex: 0.3, taper: false, alpha: 0.8 });
  [[-75, -250], [5, -290], [80, -245], [-30, -215]].forEach(([dx, dy], i) => strokeG(g, crPts([[x + 3 * s, y - 130 * s], [x + dx * 0.45 * s, y + (dy + 60) * s], [x + dx * s, y + dy * s]], false, 6), (u) => lerp(13, 6, u) * s, '#6C5341', { tex: 0.35, taper: false, seed: seed + i }));
  // canopy: a rounded mass of small, dense leaves (deep green, soft even light)
  const cy = y - 330 * s;
  const B = [[-125, 40, 76], [-75, -30, 96], [10, -62, 106], [98, -26, 92], [138, 40, 74], [-42, 56, 88], [58, 60, 90], [0, 8, 100]];
  const dark = new Path2D(), mid = new Path2D();
  B.forEach(([dx, dy, r], i) => {
    toPath(roughen(ellipsePts(x + dx * s, cy + dy * s, r * s, r * 0.9 * s, 0), { amp: 2.4, seed: seed + i }), true, dark);
    toPath(roughen(ellipsePts(x + (dx - 10) * s, cy + (dy - 16) * s, r * 0.78 * s, r * 0.66 * s, 0), { amp: 2, seed: seed + 20 + i }), true, mid);
  });
  fillG(g, dark, '#235639', { tex: 0.4, kind: 'dabs', scale: 0.5 });
  fillG(g, mid, '#2E6942', { tex: 0.4, kind: 'dabs', scale: 0.5 });
  // fine leaf texture over the whole crown and along the rim (small leaves, a few twigs showing through)
  const LC = ['#1D4930', '#3A7848', '#2A5E3D', '#4B8B52', '#336E44'];
  for (let i = 0; i < 230; i++) {
    const [dx, dy, r] = B[Math.floor(R() * B.length)], a = R() * TAU, d = i < 120 ? 0.84 + R() * 0.2 : Math.sqrt(R()) * 0.85;
    const lx = x + (dx + Math.cos(a) * r * d) * s, ly = cy + (dy + Math.sin(a) * r * 0.9 * d) * s, col = LC[Math.floor(R() * LC.length)], rot = R() * TAU;
    blob(g, lx, ly, 7 * s, 2.9 * s, col, seed + 100 + i, { n: 10, rot, amp: 0.4, tex: 0.15 });
  }
  for (let i = 0; i < 6; i++) { const a = -Math.PI * (0.2 + R() * 0.6), L = (40 + R() * 40) * s, bx = x + (R() - 0.5) * 120 * s, by = cy + (R() * 60) * s; strokeG(g, [[bx, by], [bx + Math.cos(a) * L, by + Math.sin(a) * L]], 2.6 * s, '#4C3A2C', { tex: 0, taper: true, alpha: 0.7 }); }
  // fruit hanging low under the canopy, within reach (69:23, 76:14), well spaced, the branches never empty
  const under = (dx) => { let b = -1e9; B.forEach(([bx, by, r]) => { const q = (dx - bx) / r; if (Math.abs(q) < 1) b = Math.max(b, by + 0.9 * r * Math.sqrt(1 - q * q)); }); return b; };
  const XS = [-126, -72, -20, 30, 80, 126];
  XS.forEach((fx0, i) => {
    const fx = fx0 + (R() - 0.5) * 16, r = (17 + R() * 4.5) * s, bot = under(fx);
    const fy = cy + (bot - [24, 2, 16, -4, 20, 6][i] + R() * 8) * s + r * 0.5;
    strokeG(g, [[x + (fx - 5) * s, cy + (bot - 38) * s], [x + fx * s, fy - r - 6 * s]], 3 * s, '#4F3B2C', { tex: 0, taper: true });
    pomegranate(g, x + fx * s, fy, r, seed + 300 + i * 11, (R() - 0.5) * 0.25);
  });
  [[-62, -6], [74, -18], [6, 30]].forEach(([fx, fy], i) => pomegranate(g, x + fx * s, cy + fy * s, (16 + R() * 3) * s, seed + 400 + i * 11, (R() - 0.5) * 0.3));
}
function datePalm(g, x, y, s, seed) {
  // a date palm (55:68): slender trunk with leaf-base scars, arching pinnate fronds, bunches of dates hanging below the crown
  const R = rng(seed), Ht = 590 * s, top = [x + 24 * s, y - Ht];
  const sp = crPts([[x, y + 2], [x + 3 * s, y - Ht * 0.4], [x + 12 * s, y - Ht * 0.76], top], false, 12);
  const wAt = (u) => lerp(34, 22, u) * s;
  strokeG(g, sp, (u) => wAt(u), '#7D6447', { tex: 0.55, taper: false, dir: -Math.PI / 2, scale: 0.3 });
  strokeG(g, sp.map(([px, py]) => [px + 8 * s, py]), (u) => wAt(u) * 0.38, '#634E37', { tex: 0.3, taper: false, alpha: 0.85 });
  g.save(); g.lineCap = 'round'; g.strokeStyle = 'rgba(86,68,47,0.8)'; g.lineWidth = 2.2 * s;
  for (let k = 0; k < 34; k++) { const u = (k + 0.5) / 34, p = sp[Math.min(sp.length - 1, Math.round(u * (sp.length - 1)))], ww = wAt(u) * 0.48; g.beginPath(); g.moveTo(p[0] - ww, p[1] + 3 * s); g.lineTo(p[0], p[1] - 3 * s); g.lineTo(p[0] + ww, p[1] + 3 * s); g.stroke(); }
  g.restore();
  const frond = (deg, L, col, colL, rib) => {
    const a = (deg * Math.PI) / 180, droop = 0.3 + 0.5 * (1 - Math.abs(Math.sin(a)));
    const P = []; for (let i = 0; i <= 20; i++) { const u = i / 20; P.push([top[0] + Math.cos(a) * L * u, top[1] + Math.sin(a) * L * u + droop * L * u * u]); }
    const pa = new Path2D(), pb = new Path2D();
    for (let i = 2; i <= 20; i++) {
      const u = i / 20, p = P[i], q = P[i - 1]; let tx = p[0] - q[0], ty = p[1] - q[1]; const tl = Math.hypot(tx, ty) || 1; tx /= tl; ty /= tl;
      const nx = -ty, ny = tx, len = 56 * s * (1 - 0.7 * Math.pow(u, 1.4)) * (0.85 + R() * 0.3);
      for (const sd of [-1, 1]) {
        let dx = tx * 0.55 + nx * sd * 0.83, dy = ty * 0.55 + ny * sd * 0.83 + 0.55; const dl = Math.hypot(dx, dy); dx /= dl; dy /= dl;
        const pp = R() < 0.35 ? pb : pa; pp.moveTo(p[0], p[1]); pp.quadraticCurveTo(p[0] + dx * len * 0.6, p[1] + dy * len * 0.5, p[0] + dx * len, p[1] + dy * len + len * 0.12);
      }
    }
    g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
    g.lineWidth = 3.4 * s; g.strokeStyle = col; g.stroke(pa); g.strokeStyle = colL; g.stroke(pb);
    g.restore();
    strokeG(g, P, (u) => lerp(5.5, 1.5, u) * s, rib, { tex: 0.2, taper: false });
  };
  // back fronds (darker), then the dates, then the front fronds (lighter)
  [[-150, 270], [-126, 280], [-104, 262], [-76, 258], [-54, 280], [-30, 270]].forEach(([d, L]) => frond(d + (R() - 0.5) * 6, (L + R() * 30) * s, '#4C763F', '#5C8647', '#5D6F35'));
  const bunch = (dx, sd) => {
    const RB = rng(sd), p0 = [top[0] + dx * 0.25, top[1] + 8 * s], p1 = [top[0] + dx * 0.9, top[1] + 40 * s], p2 = [top[0] + dx * 1.1, top[1] + 66 * s];
    strokeG(g, crPts([p0, p1, p2], false, 6), 5 * s, '#C79843', { tex: 0.2, taper: false });
    const DC = ['#C9742E', '#B85E28', '#D88E36', '#A84E26', '#DFA03E'];
    for (let k = 0; k < 9; k++) {
      const ang = Math.PI / 2 + (k - 4) * 0.12 + (RB() - 0.5) * 0.08, L = (58 + RB() * 30) * s, e = [p2[0] + Math.cos(ang) * L, p2[1] + Math.sin(ang) * L];
      strokeG(g, [p2, e], 1.6 * s, '#B88A3E', { tex: 0, taper: false });
      for (let j = 0; j < 6; j++) { const u = 0.28 + j * 0.13 + RB() * 0.04; blob(g, lerp(p2[0], e[0], u) + (RB() - 0.5) * 6 * s, lerp(p2[1], e[1], u), 4.3 * s, 6.2 * s, DC[Math.floor(RB() * DC.length)], sd + k * 10 + j, { n: 10, amp: 0.25, tex: 0.15, rot: ang - Math.PI / 2 }); }
    }
  };
  bunch(-58 * s, seed + 70); bunch(-18 * s, seed + 71); bunch(26 * s, seed + 72); bunch(62 * s, seed + 73);
  blob(g, top[0], top[1] + 4 * s, 20 * s, 14 * s, '#56602F', seed + 80, { amp: 1, tex: 0.3 });
  [[-178, 290], [-160, 300], [-138, 270], [-114, 250], [-66, 252], [-42, 280], [-18, 296], [4, 280], [-198, 250]].forEach(([d, L]) => frond(d + (R() - 0.5) * 6, (L + R() * 30) * s, '#6C984C', '#86AD5C', '#6C7C3C'));
}
function paintGarMid(g) {
  kosk(g, AH + 250, -96, 1.0, 6210);
  datePalm(g, AH - 400, -48, 1.0, 6250);
  [[AH - 660, -50, 0.92], [AH - 130, -44, 1.04], [AH + 600, -46, 1.04], [AH + 900, -54, 0.9], [AH + 1180, -48, 1.0], [AH + 1400, -52, 0.92]].forEach(([x, y, s], i) => pomTree(g, x, y, s, 6300 + i * 31));
  // grass at the foot of the trees; the bank in front stays low (the lights rest there)
  const R = rng(6450), FC = ['#FBF3E4', '#F2C7C0', '#F3D97A'];
  for (let x = GX0 + 60; x < GX1 - 60; x += 15) { const y = -36 + R() * 18, h = 10 + R() * 12, c = R(), f = R(); tuft(g, x + R() * 8, y, h, c < 0.5 ? '#2F6A3A' : '#46864A', 6460 + Math.round(x), 4); if (f < 0.14) wildFlower(g, x, y - 4, 1.0, FC[Math.floor(c * 3)], 6470 + Math.round(x)); }
  for (let x = GX0 + 80; x < GX1 - 80; x += 34) { const y = 2 + R() * 26, h = 6 + R() * 5; if (R() < 0.6) tuft(g, x + R() * 14, y, h, R() < 0.5 ? '#4C8A46' : '#5E9C52', 6480 + Math.round(x), 3); }
}
// the river: surface water flowing beneath the trees (2:25), clear, never from the sky
const RIV = { x0: AH - 780, x1: AH + 1420 };
const rivW = (x) => smooth(invlerp(RIV.x0, RIV.x0 + 180, x)) * smooth(invlerp(RIV.x1, RIV.x1 - 180, x));
const rivMid = (x) => (44 + 5 * Math.sin(x * 0.0042 + 0.5) + 132 + 6 * Math.sin(x * 0.0037 + 1.7)) / 2;
const rivTop = (x) => lerp(rivMid(x), 44 + 5 * Math.sin(x * 0.0042 + 0.5), rivW(x));
const rivBot = (x) => lerp(rivMid(x), 132 + 6 * Math.sin(x * 0.0037 + 1.7), rivW(x));
function paintRiver(g) {
  const top = [], bot = [];
  for (let x = RIV.x0; x <= RIV.x1; x += 10) { top.push([x, rivTop(x)]); bot.push([x, rivBot(x)]); }
  const body = rough([...top, ...bot.slice().reverse()], { amp: 1.2, seed: 6500 });
  fillG(g, body, '#74B0B4', { tex: 0.35, dir: 0, scale: 0.6 });
  g.save(); g.clip(body);
  // the far edge mirrors the green bank (darker), lighter long streaks across the clear water
  fillG(g, rough([...top, ...top.map(([x, y]) => [x, y + 16 + noise1(x * 0.02, 6501) * 4]).reverse()], { amp: 1, seed: 6502 }), '#4C8A88', { tex: 0.3, dir: 0, scale: 0.5, alpha: 0.9 });
  const R = rng(6503);
  for (let i = 0; i < 70; i++) { const x = lerp(RIV.x0, RIV.x1, R()), y = lerp(rivTop(x) + 22, rivBot(x) - 8, R()); strokeG(g, [[x, y], [x + 70 + R() * 90, y + (R() - 0.5) * 2]], 3 + R() * 3, R() < 0.6 ? '#93C6C6' : '#62A0A4', { tex: 0, taper: true, alpha: 0.7 }); }
  // clear shallows at the near edge: pebbles seen through the water
  for (let i = 0; i < 110; i++) { const x = lerp(RIV.x0 + 120, RIV.x1 - 120, R()), y = rivBot(x) - 3 - R() * 9; blob(g, x, y, 2.5 + R() * 3, 1.6 + R() * 1.6, R() < 0.5 ? '#B4B08E' : '#98A38C', 6510 + i, { tex: 0, amp: 0.3, alpha: 0.75 }); }
  g.restore();
  // banks: an overhanging grassy lip on the far side, a soft lip on the near side
  strokeG(g, top, 6, '#3A6E38', { tex: 0.3, taper: true });
  strokeG(g, bot, 5, '#5A9248', { tex: 0.3, taper: true, alpha: 0.9 });
}
const RIPPLES = (() => { const R = rng(6520); return Array.from({ length: 64 }, () => ({ sp: 0.025 + R() * 0.025, ph: R(), yv: R(), len: 34 + R() * 36, dy: (R() - 0.5) * 2.5, col: R() < 0.55 ? '#D2ECE8' : '#5B9A9E' })); })();
function drawRipples(ctx, t, x0, x1) {
  const span = RIV.x1 - RIV.x0 - 300;
  for (const q of RIPPLES) {
    const u = (q.ph + t * q.sp) % 1, x = RIV.x0 + 150 + u * span;
    if (x < x0 - 100 || x > x1 + 20) continue;
    const yt = rivTop(x), yb = rivBot(x);
    if (yb - yt < 40) continue;
    const y = lerp(yt + 20, yb - 12, q.yv), fade = Math.min(1, u * 8, (1 - u) * 8);
    strokeG(ctx, [[x, y], [x + q.len, y + q.dy]], 3, q.col, { tex: 0, taper: true, alpha: 0.8 * fade });
  }
}
function paintGarNear(g) {
  // the near bank: lush grass and clumps of small flowers (low; nothing tall stands in front of the bank where the lights rest)
  const R = rng(6600);
  for (let x = GX0 + 40; x < GX1 - 40; x += 12) { const yb = rivBot(x); if (rivW(x) < 0.3) continue; tuft(g, x + R() * 6, yb + 6 + R() * 8, 12 + R() * 12, R() < 0.5 ? '#3E7A3A' : '#5E9C4E', 6610 + Math.round(x), 4); }
  for (let i = 0; i < 260; i++) { const x = lerp(GX0 + 40, GX1 - 40, R()), y = 160 + Math.pow(R(), 1.2) * 520, s = 1 + (y - 150) / 700, c = R(); tuft(g, x, y, (12 + R() * 14) * s, c < 0.4 ? '#3B7A38' : c < 0.75 ? '#468640' : '#5A9A4C', 6700 + i, 4); }
  const FC = ['#FBF3E4', '#F2C7C0', '#F3D97A', '#FBF3E4', '#D9C4E6'];
  for (let i = 0; i < 34; i++) {
    const cx = lerp(GX0 + 60, GX1 - 60, R()), cy = 200 + Math.pow(R(), 1.1) * 440, s = 1 + (cy - 150) / 700, col = FC[Math.floor(R() * FC.length)], n = 3 + Math.floor(R() * 5);
    for (let k = 0; k < n; k++) wildFlower(g, cx + (R() - 0.5) * 60 * s, cy + (R() - 0.5) * 22 * s, 1.35 * s, col, 6900 + i * 10 + k);
  }
}
export function drawGarden(ctx, cx, t, x0, x1) {
  if (x1 < GX0 - 120 || x0 > GX1 + 120) return;
  farHills(ctx, x0, x1, -230, 110, 61, '#A9BE96', 0.7 * zoneWeights(CAMX)[2]);
  layer(ctx, 'w3e10_gar_far', GX0 - 220, -1060, GX1 - GX0 + 440, 940, paintGarFar);
  drawFloor(ctx);
  layer(ctx, 'w3e10_gar_mid', GX0 - 60, -840, GX1 - GX0 + 120, 890, paintGarMid);
  layer(ctx, 'w3e10_gar_river', RIV.x0 - 20, 24, RIV.x1 - RIV.x0 + 40, 134, paintRiver);
  drawRipples(ctx, t, x0, x1);
  layer(ctx, 'w3e10_gar_near', GX0 - 60, 110, GX1 - GX0 + 120, 640, paintGarNear);
}
