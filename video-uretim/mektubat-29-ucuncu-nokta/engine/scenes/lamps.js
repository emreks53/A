// lamps.js — "two lamps" simile (Mektubat 29, 3. Nokta), global video time t ∈ [35.3, 42.3].   v9
// "Bâki bir lambayı, bir dakika yaşayacak ve sönecek bir lamba ile mübadele etmek gibidir."
// Evening interior: a plain plum wall with a long wooden wall shelf (no niche, no arch). A plain Ottoman brass lantern
// with clear flat glass panes and an oil font (the lasting lamp: steady flame, steady light) stands on the shelf; a short
// candle stub on a plain tin holder burns on the same shelf (already lit, revealed by the camera). Two hands (one person
// off-frame left, cream shirt) swap them; the stub melts down fast, gutters and goes out, a thin wisp of smoke rises and
// the room goes dark. No dial or clock, no rings/halos/bloom/rays, no glowing piercings, no light gathering, emerging or
// self-igniting, no light effects on any word (client rules). All light is a soft physical falloff on the wall and shelf.
import { W, H, TAU, clamp, lerp, invlerp, E, seg, env, rng, noise1, noise2, css, mix, crPts, rough, roughen, fillG, dabs, strokeG, sprite, camAt, ellipsePts, glow } from '../core.js';

// ------------------------------------------------------------------ timing (video seconds)
const T = {
  revA: 35.64, revB: 35.95,                 // plain full-frame crossfade from the flat flood to the finished scene
  baki: 36.191, lamba: 36.751, dakika: 37.531, yasa: 38.131, sonecek: 38.852, birLamba: 39.312,
  mub: 40.152, etmek: 40.712, gibidir: 41.032, nightA: 41.4, night: 41.9,
};
const FLOOD = '#F2D79A', NIGHT = '#161D2E';
const DRAIN0 = 38.08;                       // the compressed "minute" runs DRAIN0 → gibidir

// ------------------------------------------------------------------ layout (world px; the camera maps world → screen)
const LEDGE = 985;                          // top surface of the wooden ledge where objects stand
const LIGHT_Y = 991;                        // the ledge blocks lamp light below this line
const NCX = 585;                            // the lantern's place on the shelf (right of the frame centre in the two-lamp shot)
const KP = [NCX, LEDGE];                    // lantern base centre (its "place", where the candle lands)
const CP = [222, LEDGE];                    // candle base centre at first
const CL = [NCX, LEDGE];                    // candle landing: the lantern's place
const K_GRIP = [0, -301];                   // lantern local: top bar of the carrying ring (the hand grips here)
const K_NOZ = [0, -80];                     // lantern local: wick of the oil font inside the glass (flame base)
const C_CEN = [0, -60];                     // candle local: body centre (light probe, kinematics tool)
const CW = 15;                              // candle half-width (wax): a thin stub
const Y_SOCK = -27;                         // candle local: top of the holder's socket (the wax stands on it)
const WAX0 = 58, WAX1 = 10;                 // wax height at the start of the "minute" → at its end (a stub that melts down)

// background sprite (world region, resolution)
const BG = { x0: -130, y0: -40, w: 1320, h: 1960, s: 1.3 };   // (v9: wider, the opening camera sits further right)

// ------------------------------------------------------------------ palette: 4 light levels [unlit, plum, rose, warm]
const PAL = {
  wall: ['#262541', '#3B2C4D', '#664260', '#B47C68'],
  wallFar: ['#211F3A', '#332846', '#573A56', '#9C6A5E'],
  wallTop: ['#1E1D36', '#2F2542', '#4F3450', '#946256'],
  lowWall: ['#1E1D35', '#2B2340', '#45304C', '#7A5254'],
  frame: ['#3A3752', '#574560', '#906A76', '#E3B98C'],
  frameShade: ['#2C2A43', '#433450', '#6E4E63', '#BE8E6C'],
  gold: ['#4C4659', '#6E5A62', '#A88468', '#F2D08A'],
  dot: ['#55506A', '#7A666E', '#BC9A78', '#F7E2A8'],
  ledgeTop: ['#3B2C2E', '#4F3536', '#7C4D40', '#D9A06A'],
  ledgeFront: ['#2A2024', '#2A2024', '#2A2024', '#2A2024'],
  ledgeLine: ['#1F181D', '#1F181D', '#1F181D', '#1F181D'],
  under: ['#151324', '#151324', '#151324', '#151324'],
};
// light: a point light at distance d0 from a flat wall lights it with E(r) ∝ (1 + (r/d0)²)^-1.5 (smooth, no edge).
// The falloff value is mapped through three smooth bands onto the pre-lit copies of the wall (plum, rose, warm).
const K_D0 = 175;                           // lantern: effective wall distance (sets the size of its soft pool)
const C_D0 = 92;                            // candle stub: a smaller, weaker pool
const L_BANDS = [[0.03, 0.2], [0.12, 0.45], [0.3, 0.72]];   // smoothstep ranges (plum, rose, warm) of I·E(r)
const WALL_AY = 0.9;                        // pools a touch wider than tall (the shelf runs sideways)

// ------------------------------------------------------------------ camera (world centre x,y and zoom)
const CAM = [
  { t: 35.64, x: 690, y: 932, z: 1.39 },                       // the lantern left of centre; the lit candle stub is still off-frame left
  { t: 36.8, x: 684, y: 930, z: 1.355, ease: E.outSine },      // one slow drift that only decelerates (no event on any word)
  { t: 37.45, x: 470, y: 930, z: 1.16, ease: E.inOutCubic },   // two-lamp framing, settled before "bir dakika"
  { t: 39.0, x: 472, y: 929, z: 1.17, ease: E.inOutSine },     // slow drift
  { t: 39.6, x: 466, y: 926, z: 1.12, ease: E.inOutSine },     // small reframe for the swap, then locked
  { t: 40.93, x: 466, y: 926, z: 1.12, ease: E.linear },
  { t: 41.9, x: 585, y: 905, z: 1.6, ease: (u) => Math.pow(Math.sin((Math.PI / 2) * clamp(u)), 1.5) },   // push in on the dying candle (soft start from rest, builds early, settles)
];
const camOf = (t) => camAt(CAM, t);
const REF = { x: 470, y: 930, z: 1.16 };                     // reference camera (the drape is designed in screen px at it)
const setCam = (ctx, c) => ctx.setTransform(c.z, 0, 0, c.z, W / 2 - c.x * c.z, H / 2 - c.y * c.z);
const toScreen = (c, p) => [W / 2 + (p[0] - c.x) * c.z, H / 2 + (p[1] - c.y) * c.z];
const visRect = (c) => [c.x - W / 2 / c.z, c.y - H / 2 / c.z, c.x + W / 2 / c.z, c.y + H / 2 / c.z];

// ------------------------------------------------------------------ small geometry helpers
const rot2 = (p, a) => { const c = Math.cos(a), s = Math.sin(a); return [p[0] * c - p[1] * s, p[0] * s + p[1] * c]; };
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const len = (v) => Math.hypot(v[0], v[1]);
const lerp2 = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u)];
const nrm = (v) => { const l = len(v) || 1; return [v[0] / l, v[1] / l]; };
function bez(P, u) { const [a, b, c, d] = P, v = 1 - u; return [v * v * v * a[0] + 3 * v * v * u * b[0] + 3 * v * u * u * c[0] + u * u * u * d[0], v * v * v * a[1] + 3 * v * v * u * b[1] + 3 * v * u * u * c[1] + u * u * u * d[1]]; }
function polyPath(pts, path = new Path2D()) { path.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) path.lineTo(pts[i][0], pts[i][1]); path.closePath(); return path; }
function capsule(a, b, wa, wb, n = 8) {
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1e-6, ux = dx / l, uy = dy / l, nx = -uy, ny = ux, pts = [];
  pts.push([a[0] + nx * wa, a[1] + ny * wa], [b[0] + nx * wb, b[1] + ny * wb]);
  for (let i = 1; i < n; i++) { const t = (i / n) * Math.PI, c = Math.cos(t), s = Math.sin(t); pts.push([b[0] + (nx * c + ux * s) * wb, b[1] + (ny * c + uy * s) * wb]); }
  pts.push([b[0] - nx * wb, b[1] - ny * wb], [a[0] - nx * wa, a[1] - ny * wa]);
  for (let i = 1; i < n; i++) { const t = (i / n) * Math.PI, c = Math.cos(t), s = Math.sin(t); pts.push([a[0] + (-nx * c - ux * s) * wa, a[1] + (-ny * c - uy * s) * wa]); }
  return pts;
}
function resampleN(pts, N) {
  const n = pts.length, sg = []; let tot = 0;
  for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n], d = Math.hypot(b[0] - a[0], b[1] - a[1]); sg.push(d); tot += d; }
  const out = []; let i = 0, acc = 0;
  for (let k = 0; k < N; k++) {
    const s = (tot * k) / N;
    while (i < n - 1 && acc + sg[i] < s) { acc += sg[i]; i++; }
    const a = pts[i], b = pts[(i + 1) % n], u = (s - acc) / (sg[i] || 1);
    out.push([lerp(a[0], b[0], u), lerp(a[1], b[1], u)]);
  }
  return out;
}
/** arc-length parameterised Catmull-Rom path */
function mkPath(pts, per = 24) {
  const P = crPts(pts, false, per), acc = [0];
  for (let i = 1; i < P.length; i++) acc.push(acc[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  return { P, acc, L: acc[acc.length - 1] };
}
function pathAt(pa, s) {
  const { P, acc } = pa; s = clamp(s, 0, pa.L);
  let lo = 0, hi = acc.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (acc[m] < s) lo = m; else hi = m; }
  const u = (s - acc[lo]) / ((acc[hi] - acc[lo]) || 1);
  return [lerp(P[lo][0], P[hi][0], u), lerp(P[lo][1], P[hi][1], u)];
}
/** distance travelled with a smooth trapezoid speed profile (ramp up a s, cruise at vmax, ramp down d s, stop at L) */
function travel(tau, L, vmax, a, d) {
  if (tau <= 0) return 0;
  const cr = Math.max(0, L / vmax - (a + d) / 2);
  if (tau < a) { const x = tau / a; return vmax * a * (x * x * x - (x * x * x * x) / 2); }
  let s = (vmax * a) / 2;
  if (tau < a + cr) return s + vmax * (tau - a);
  s += vmax * cr;
  const sg = tau - a - cr;
  if (sg < d) { const y = sg / d; return s + vmax * (sg - d * (y * y * y - (y * y * y * y) / 2)); }
  return Math.min(L, s + (vmax * d) / 2);
}

// ------------------------------------------------------------------ background: plain wall with a long wooden wall shelf
function nearCols(c, k = 1) { return [mix(c, '#FFF6E8', 0.055 * k), mix(c, '#0E0C18', 0.1 * k), mix(c, '#7A4A6A', 0.07 * k), mix(c, '#FFF6E8', 0.028 * k), mix(c, '#0E0C18', 0.05 * k)]; }
function paintWall(g, li) {
  const C = (k) => PAL[k][li];
  const X0 = BG.x0, Y0 = BG.y0, X1 = BG.x0 + BG.w, Y1 = BG.y0 + BG.h;
  g.save(); g.scale(BG.s, BG.s); g.translate(-X0, -Y0);
  const full = new Path2D(); full.rect(X0, Y0, BG.w, BG.h);
  // flat value bands: darker high wall (above the frieze), mid wall, darker low wall (below the ledge)
  g.fillStyle = css(C('wall')); g.fillRect(X0, Y0, BG.w, BG.h);
  const dn = (x, y) => Math.hypot((x - NCX) * 0.85, (y - 690) * 0.75);   // distance from the lamp area → dab size/density
  // far wall: larger, sparser, darker dabs; near the lamps: tighter, finer
  dabs(g, full, { colors: nearCols(C('wallFar'), 1.1), n: 900, len: [110, 240], wid: [16, 28], dirJit: 0.05, seed: 204, bbox: [X0, 300, X1, 1110], mask: (x, y) => dn(x, y) > 330 });
  dabs(g, full, { colors: nearCols(C('wall')), n: 1300, len: [50, 130], wid: [9, 17], dirJit: 0.05, seed: 202, bbox: [X0, 300, X1, 1110], mask: (x, y) => dn(x, y) < 470 });
  // high wall band
  fillG(g, rough([[X0 - 20, Y0 - 20], [X1 + 20, Y0 - 20], [X1 + 20, 300], [700, 306], [200, 298], [X0 - 20, 302]], { amp: 5, seed: 3 }), C('wallTop'), { tex: 0.4, scale: 0.7 });
  dabs(g, full, { colors: nearCols(C('wallTop'), 1.1), n: 420, len: [100, 230], wid: [14, 26], dirJit: 0.05, seed: 203, bbox: [X0, Y0, X1, 300] });
  // frieze band
  fillG(g, rough([[X0 - 10, 286], [X1 + 10, 286], [X1 + 10, 312], [X0 - 10, 312]], { amp: 1.5, seed: 9 }), C('frameShade'), { tex: 0.5, dir: 0, scale: 0.5 });
  fillG(g, rough([[X0 - 10, 291], [X1 + 10, 291], [X1 + 10, 294], [X0 - 10, 294]], { amp: 0.6, seed: 10 }), C('gold'), { tex: 0.3 });
  { const p = new Path2D(); for (let x = X0 + 8; x < X1; x += 26) { const y = 303; p.moveTo(x, y - 5); p.lineTo(x + 5, y); p.lineTo(x, y + 5); p.lineTo(x - 5, y); p.closePath(); } fillG(g, p, C('dot'), { tex: 0.2 }); }
  // low wall (wainscot) below the ledge: flat darker band, sparse broad dabs, a quiet border with tiny lozenges
  fillG(g, rough([[X0 - 10, 1096], [X1 + 10, 1092], [X1 + 10, Y1 + 10], [X0 - 10, Y1 + 10]], { amp: 2, seed: 60 }), C('lowWall'), { tex: 0.45, dir: 0, scale: 0.7 });
  dabs(g, full, { colors: nearCols(C('lowWall'), 0.8), n: 520, len: [120, 260], wid: [16, 30], dirJit: 0.04, seed: 205, bbox: [X0, 1110, X1, Y1] });
  fillG(g, rough([[X0 - 10, 1092], [X1 + 10, 1088], [X1 + 10, 1100], [X0 - 10, 1104]], { amp: 1, seed: 61 }), mix(C('lowWall'), C('frameShade'), 0.5), { tex: 0.35 });
  { const p = new Path2D(); for (let x = X0 + 10; x < X1; x += 30) { const y = 1096; p.moveTo(x, y - 3.5); p.lineTo(x + 6, y); p.lineTo(x, y + 3.5); p.lineTo(x - 6, y); p.closePath(); } fillG(g, p, mix(C('lowWall'), C('dot'), 0.28), { tex: 0.1 }); }

  // wooden wall shelf: crisp flat under-shadow band, brackets (corbels), front face, top face
  fillG(g, rough([[X0 - 10, 1024], [X1 + 10, 1024], [X1 + 10, 1062], [X0 - 10, 1058]], { amp: 1.6, seed: 50 }), C('under'), { tex: 0.3, dir: 0 });
  for (const cx of [336, 834, -60, 1180]) {
    const cb = rough([[cx - 17, 1020], [cx + 17, 1020], [cx + 15, 1046], [cx + 6, 1068], [cx - 6, 1068], [cx - 15, 1046]], { amp: 1, seed: cx | 0 });
    fillG(g, cb, C('ledgeFront'), { tex: 0.5, dir: Math.PI / 2, scale: 0.4 });
    fillG(g, rough([[cx + 5, 1022], [cx + 17, 1022], [cx + 15, 1046], [cx + 6, 1068], [cx + 2, 1066]], { amp: 0.8, seed: (cx | 0) + 1 }), C('ledgeLine'), { tex: 0.4, alpha: 0.8 });
  }
  const front = rough([[X0 - 10, 990], [X1 + 10, 990], [X1 + 10, 1026], [X0 - 10, 1026]], { amp: 1.4, seed: 51 });
  fillG(g, front, C('ledgeFront'), { tex: 0.7, dir: 0, scale: 0.5, squash: 0.6 });
  dabs(g, front, { colors: nearCols(C('ledgeFront'), 0.8), n: 90, len: [60, 200], wid: [3, 6], seed: 52, bbox: [X0, 990, X1, 1026] });
  fillG(g, rough([[X0 - 10, 1019], [X1 + 10, 1019], [X1 + 10, 1026], [X0 - 10, 1026]], { amp: 0.8, seed: 53 }), C('ledgeLine'), { tex: 0.3 });
  const top = rough([[X0 - 10, 972], [X1 + 10, 972], [X1 + 10, 991], [X0 - 10, 991]], { amp: 1.1, seed: 54 });
  fillG(g, top, C('ledgeTop'), { tex: 0.6, dir: 0, scale: 0.45, squash: 0.6 });
  dabs(g, top, { colors: nearCols(C('ledgeTop'), 0.8), n: 70, len: [60, 200], wid: [3, 5], seed: 55, bbox: [X0, 972, X1, 991] });
  g.restore();
}

// ------------------------------------------------------------------ lantern (fener): plain Ottoman brass-and-glass lantern, hexagonal frame (one face to the viewer),
// clear flat glass panes (the wall shows through them), a brass oil font with the wick, a plain solid faceted cap with a
// few small dark vent holes (nothing glows through the brass, no pattern is thrown), a plain carrying ring on top.
// Local px: base centre at (0,0), up = −y. A hexagon seen face-on: the front corners sit at half the outer half-width.
const LT = { yB: -42, yT: -178, wB: 46, wT: 52 };
const ltW = (y) => lerp(LT.wB, LT.wT, (y - LT.yB) / (LT.yT - LT.yB));   // outer silhouette half-width of the glass chamber
const ltF = (y) => 0.5 * ltW(y);                                          // front-face half-width
const DOME = { y0: -206, y1: -254 };
const domeW = (y) => { const u = clamp((DOME.y0 - y) / (DOME.y0 - DOME.y1)); return 8 + 46 * (1 - Math.pow(u, 1.55)) * (1 + 0.1 * Math.sin(Math.PI * u)); };
const KB = { base: '#D29C3E', shade: '#9A5E24', deep: '#5E3418', light: '#EDC46E', ivory: '#FBF0D0', band: '#6E3F1A',
  glass: '#F4D592', glassHi: '#FBEBC4', glassL: '#E6B874', glassR: '#EFC888', glassSideHi: '#F6DCA6', hole: '#F9DE98', post: '#7E4A20' };
const KSPR = { x0: -74, y0: -310, w: 148, h: 318, s: 2 };
function paintLantern(g) {
  const F = (p, c, o = {}) => fillG(g, p, c, { tex: 0.4, scale: 0.3, ...o });
  const R = (pts, seed, amp = 0.45, step = 2.5) => rough(pts, { amp, seed, step });
  const clip = (cp, fn) => { g.save(); g.clip(cp); fn(); g.restore(); };
  const sideR = mix(KB.base, KB.light, 0.35);           // light comes from the upper right: left faces shade, right faces light
  /** a hexagonal band (y0 bottom → y1 top) with half-widths wb/wt, three visible faces, optional small dark vent holes */
  const hexBand = (y0, y1, wb, wt, seed, vents) => {
    const fb = wb / 2, ft = wt / 2;
    F(R([[-wb, y0], [-fb, y0], [-ft, y1], [-wt, y1]], seed, 0.35), KB.shade, { dir: 0 });
    F(R([[fb, y0], [wb, y0], [wt, y1], [ft, y1]], seed + 1, 0.35), sideR, { dir: 0 });
    F(R([[-fb, y0], [fb, y0], [ft, y1], [-ft, y1]], seed + 2, 0.35), KB.base, { dir: 0 });
    if (vents) {   // plain round vent holes, dark (no light shows through them)
      const ym = (y0 + y1) / 2, f = (fb + ft) / 2, w = (wb + wt) / 2, hole = new Path2D();
      for (const k of [-0.62, -0.21, 0.21, 0.62]) polyPath(ellipsePts(k * f, ym, 1.6, 1.6, 8), hole);
      for (const sd of [-1, 1]) polyPath(ellipsePts(sd * (f + w) / 2, ym, 0.9, 1.5, 8), hole);
      F(hole, KB.deep, { tex: 0, alpha: 0.9 });
    }
  };
  // --- feet + plinth + moulding
  for (const x of [-40, 40]) F(R([[x - 8, 0], [x + 8, 0], [x + 6, -8], [x - 6, -8]], 310 + x, 0.3), KB.shade, { tex: 0.25 });
  hexBand(-6, -20, 58, 56, 312, false);
  F(R([[-55, -18], [55, -18], [55, -21.5], [-55, -21.5]], 315, 0.3), KB.light, { tex: 0.15 });
  F(R([[-50, -21], [50, -21], [48, -29], [-48, -29]], 316, 0.3), KB.band, { tex: 0.25 });
  // --- glass chamber: CLEAR flat panes. The lit wall shows through them; only a faint tint (side panes a little more,
  // seen obliquely) and thin vertical reflections say "glass". The panes do not glow.
  const yB = LT.yB, yT = LT.yT;
  // --- oil font with the wick holder, standing inside the glass (a full brass font, lit from above by its flame)
  const font = R(crPts([[-12, -42], [12, -42], [9, -47], [16.5, -55], [16.5, -64], [10, -71], [4.5, -74], [4.5, -79], [-4.5, -79], [-4.5, -74], [-10, -71], [-16.5, -64], [-16.5, -55], [-9, -47]], true, 4), 325, 0.35, 2);
  F(font, mix(KB.base, KB.shade, 0.35), { tex: 0.25 });
  clip(font, () => {
    F(R([[-18, -40], [-5, -40], [-6, -82], [-18, -82]], 326, 0.3), mix(KB.deep, KB.shade, 0.4), { tex: 0.2 });
    F(R([[-17, -63], [17, -63], [17, -82], [-17, -82]], 327, 0.4), mix(KB.base, KB.light, 0.45), { tex: 0.15 });
    F(R([[6, -61], [10, -61], [10, -48], [6, -48]], 328, 0.2), KB.light, { tex: 0, alpha: 0.6 });
  });
  { const rimF = R([[-4.5, -79], [4.5, -79], [4.5, -80.6], [-4.5, -80.6]], 3281, 0.2, 1); F(rimF, KB.deep, { tex: 0 }); }
  const front = R([[-ltF(yB), yB], [ltF(yB), yB], [ltF(yT), yT], [-ltF(yT), yT]], 320, 0.3);
  F(R([[-ltW(yB), yB], [-ltF(yB), yB], [-ltF(yT), yT], [-ltW(yT), yT]], 321, 0.3), '#C9A77E', { tex: 0, alpha: 0.24 });
  F(R([[ltF(yB), yB], [ltW(yB), yB], [ltW(yT), yT], [ltF(yT), yT]], 322, 0.3), '#E8CFA6', { tex: 0, alpha: 0.18 });
  F(front, '#F3E6CC', { tex: 0, alpha: 0.08 });
  // reflections: a thin vertical streak on each pane (glass is flat: straight streaks, no sparkle)
  F(R([[ltF(yB) - 10, yB + 6], [ltF(yB) - 7, yB + 6], [ltF(yT) - 7, yT - 6], [ltF(yT) - 10, yT - 6]], 323, 0.2), KB.ivory, { tex: 0, alpha: 0.32 });
  F(R([[-ltW(yB) + 6, yB + 8], [-ltW(yB) + 9, yB + 8], [-ltW(yT) + 9, yT - 8], [-ltW(yT) + 6, yT - 8]], 329, 0.2), KB.ivory, { tex: 0, alpha: 0.22 });
  F(R([[ltW(yB) - 9, yB + 8], [ltW(yB) - 7, yB + 8], [ltW(yT) - 7, yT - 8], [ltW(yT) - 9, yT - 8]], 330, 0.2), KB.ivory, { tex: 0, alpha: 0.26 });
  // faint inner glass sheen next to the posts (glass thickness)
  for (const s of [-1, 1]) F(R([[s * (ltF(yB) - 5), yB + 4], [s * (ltF(yB) - 2.5), yB + 4], [s * (ltF(yT) - 2.5), yT - 4], [s * (ltF(yT) - 5), yT - 4]], 324 + s, 0.2), KB.ivory, { tex: 0, alpha: 0.2 });
  // --- lower and upper galleries: plain brass bands with a few small dark vent holes
  hexBand(-29, yB - 1, 49, 47, 330, true);
  hexBand(yT + 1, -192, 52, 54, 335, true);
  F(R([[-51, yT + 1], [51, yT + 1], [51, yT - 1.5], [-51, yT - 1.5]], 339, 0.25), KB.light, { tex: 0, alpha: 0.85 });
  // --- frame posts at the four visible corners (backlit by the glass → darker brass, warm inner sliver)
  const post = (fx, w, seed) => {
    const P = [[fx(yB) - w, yB + 1], [fx(yB) + w, yB + 1], [fx(yT) + w, yT - 1], [fx(yT) - w, yT - 1]];
    F(R(P, seed, 0.25, 2), KB.post, { dir: Math.PI / 2, tex: 0.25 });
    const s = Math.sign(fx(-100));
    F(R([[fx(yB) - s * w, yB + 1], [fx(yB) - s * (w - 1.6), yB + 1], [fx(yT) - s * (w - 1.6), yT - 1], [fx(yT) - s * w, yT - 1]], seed + 1, 0.15, 2), KB.light, { tex: 0, alpha: 0.75 });
  };
  post((y) => ltF(y), 3.2, 340); post((y) => -ltF(y), 3.2, 342);
  post((y) => ltW(y) - 2, 3, 344); post((y) => -(ltW(y) - 2), 3, 346);
  // --- cornice (overhanging, its underside catches the glass light)
  const cy0 = -192, cy1 = -206;
  F(R([[-60, cy0], [-29, cy0], [-28.5, cy1], [-57, cy1], [-61, (cy0 + cy1) / 2]], 350, 0.3), KB.shade, { dir: 0 });
  F(R([[29, cy0], [60, cy0], [61, (cy0 + cy1) / 2], [57, cy1], [28.5, cy1]], 351, 0.3), sideR, { dir: 0 });
  F(R([[-29, cy0], [29, cy0], [28.5, cy1], [-28.5, cy1]], 352, 0.3), KB.base, { dir: 0 });
  F(R([[-58, cy0 + 0.5], [58, cy0 + 0.5], [57, cy0 - 3], [-57, cy0 - 3]], 353, 0.25), KB.light, { tex: 0, alpha: 0.9 });
  F(R([[-57, cy1 + 2.5], [57, cy1 + 2.5], [57, cy1], [-57, cy1]], 354, 0.25), KB.band, { tex: 0, alpha: 0.8 });
  // --- faceted dome cap (six facets: left / front / right visible)
  const N = 14, yy = (i) => lerp(DOME.y0, DOME.y1, i / N);
  const facet = (a, b) => { const P = []; for (let i = 0; i <= N; i++) P.push([a * domeW(yy(i)), yy(i)]); for (let i = N; i >= 0; i--) P.push([b * domeW(yy(i)), yy(i)]); return P; };
  F(R(facet(-1, -0.5), 360, 0.3, 2), KB.shade, { dir: -0.6 });
  F(R(facet(0.5, 1), 361, 0.3, 2), sideR, { dir: 0.6 });
  const fF = R(facet(-0.5, 0.5), 362, 0.3, 2);
  F(fF, KB.base, { dir: Math.PI / 2 });
  clip(fF, () => F(R([[6, DOME.y0], [20, DOME.y0], [9, DOME.y1], [4, DOME.y1]], 363, 0.3), mix(KB.base, KB.light, 0.6), { tex: 0.15 }));
  // rib lines on the front corners
  for (const s of [-1, 1]) { const P = []; for (let i = 0; i <= N; i++) P.push([s * 0.5 * domeW(yy(i)), yy(i)]); strokeG(g, P, 1.8, s < 0 ? KB.deep : KB.band, { tex: 0, taper: false }); }
  // a few small round vent holes low on the cap, dark (solid brass: nothing glows through it, no pattern is thrown)
  { const hole = new Path2D(), yA = lerp(DOME.y0, DOME.y1, 0.24);
    for (const k of [-0.27, 0, 0.27]) polyPath(ellipsePts(k * domeW(yA), yA, 1.9, 1.9, 8), hole);
    for (const s of [-1, 1]) polyPath(ellipsePts(s * 0.75 * domeW(yA), yA, 1.0, 1.8, 8), hole);
    F(hole, KB.deep, { tex: 0, alpha: 0.9 }); }
  F(R([[-53, DOME.y0 + 0.5], [53, DOME.y0 + 0.5], [52, DOME.y0 - 4], [-52, DOME.y0 - 4]], 364, 0.3), KB.band, { tex: 0.2 });
  // --- neck, knob, stem and the plain carrying ring
  F(R([[-9, -253], [9, -253], [7, -261], [-7, -261]], 370, 0.3), KB.shade, { tex: 0.2 });
  const knob = R(ellipsePts(0, -267, 8.5, 6.5, 16), 371, 0.3, 1.5);
  F(knob, KB.base, { tex: 0.2 });
  clip(knob, () => { F(R(ellipsePts(-5, -266, 6, 7, 12), 372, 0.3, 1.5), KB.shade, { tex: 0 }); F(R(ellipsePts(3.5, -269, 2.2, 1.8, 8), 373, 0.2, 1), KB.ivory, { tex: 0, alpha: 0.8 }); });
  F(R([[-3, -273], [3, -273], [3, -277], [-3, -277]], 374, 0.2), KB.shade, { tex: 0 });
  const ring = new Path2D(); polyPath(ellipsePts(0, -289, 13, 15.5, 32), ring); polyPath(ellipsePts(0, -289, 8, 10.5, 28).reverse(), ring);
  g.save(); g.fillStyle = KB.base; g.fill(ring, 'nonzero'); g.restore();
  clip(ring, () => { F(R([[-16, -308], [-2, -308], [-2, -270], [-16, -270]], 375, 0.3), KB.shade, { tex: 0 }); F(R(ellipsePts(8, -296, 3, 6, 10, -0.5), 376, 0.2, 1), KB.light, { tex: 0 }); });
}
const kandilSprite = () => sprite('lamps9_lantern', KSPR.w * KSPR.s, KSPR.h * KSPR.s, (g) => { g.scale(KSPR.s, KSPR.s); g.translate(-KSPR.x0, -KSPR.y0); paintLantern(g); });

// ------------------------------------------------------------------ candle holder (pre-rendered): a plain tin chamberstick, a shallow dish with a short
// socket cup in its middle; the wax stub is procedural (it melts down). Local px: base centre (0,0), up = −y.
const SSPR = { x0: -64, y0: -34, w: 128, h: 40, s: 2 };
const TIN = { base: '#9C98A0', shade: '#6C6874', deep: '#4A4652', light: '#C8C3C6', rim: '#B5B0B6' };
const HOLDER_PTS = [[-56, -10], [56, -10], [47, -3], [32, 0], [-32, 0], [-47, -3]];
function paintHolder(g) {
  const F = (p, c, o = {}) => fillG(g, p, c, { tex: 0.35, scale: 0.3, ...o });
  // dish: underside, then the flat top with a raised rim (seen slightly from above)
  const body = rough(crPts(HOLDER_PTS, true, 6), { amp: 0.6, seed: 70, step: 2 });
  F(body, TIN.base, { dir: 0 });
  g.save(); g.clip(body); F(rough(ellipsePts(-30, 0, 38, 10, 20), { amp: 0.6, seed: 71 }), TIN.shade); F(rough(ellipsePts(30, -8, 18, 3, 14), { amp: 0.4, seed: 72 }), TIN.light, { alpha: 0.7 }); g.restore();
  F(rough(ellipsePts(0, -10, 58, 7.5, 44), { amp: 0.5, seed: 73, step: 2 }), TIN.rim, { dir: 0 });
  F(rough(ellipsePts(0, -10.4, 50, 5.2, 40), { amp: 0.4, seed: 74, step: 2 }), TIN.shade, { dir: 0 });
  // socket cup (a short tin tube with a rolled lip)
  const cup = rough([[-CW - 5, -10], [CW + 5, -10], [CW + 4, Y_SOCK + 2], [-CW - 4, Y_SOCK + 2]], { amp: 0.4, seed: 75, step: 2 });
  F(cup, TIN.base, { dir: Math.PI / 2 });
  g.save(); g.clip(cup); F(rough([[-CW - 6, -9], [-CW + 3, -9], [-CW + 2, Y_SOCK], [-CW - 6, Y_SOCK]], { amp: 0.3, seed: 76 }), TIN.shade, { tex: 0.2 });
  F(rough([[CW - 3, -9], [CW, -9], [CW, Y_SOCK], [CW - 3, Y_SOCK]], { amp: 0.2, seed: 77 }), TIN.light, { tex: 0, alpha: 0.6 }); g.restore();
  F(rough(ellipsePts(0, Y_SOCK + 1, CW + 6, 3.4, 22), { amp: 0.3, seed: 78 }), TIN.rim, { tex: 0.15 });
}
const saucerSprite = () => sprite('lamps9_holder', SSPR.w * SSPR.s, SSPR.h * SSPR.s, (g) => { g.scale(SSPR.s, SSPR.s); g.translate(-SSPR.x0, -SSPR.y0); paintHolder(g); });

// night end texture (screen space)
const nightSprite = () => sprite('lamps6_night', W, H, (g) => {
  g.fillStyle = NIGHT; g.fillRect(0, 0, W, H);
  const full = new Path2D(); full.rect(0, 0, W, H);
  dabs(g, full, { colors: [mix(NIGHT, '#FFFFFF', 0.025), mix(NIGHT, '#000000', 0.06), mix(NIGHT, '#4A3C6A', 0.05), mix(NIGHT, '#FFFFFF', 0.015)], n: 900, len: [80, 200], wid: [14, 26], dirJit: 0.04, seed: 707, bbox: [-60, -30, W + 60, H + 30] });
});
const wallSprite = (li) => sprite('lamps9_wall_' + li, BG.w * BG.s, BG.h * BG.s, (g) => paintWall(g, li));

export async function init() {
  for (let i = 0; i < 4; i++) wallSprite(i);
  kandilSprite(); saucerSprite(); nightSprite(); drapeSprite(); LM = new OffscreenCanvas(W, H);
  // warm-up: one full frame into a throwaway canvas so the first real frame of a worker is not slow
  const c = new OffscreenCanvas(W, H), g = c.getContext('2d');
  draw(g, 38.6); draw(g, 40.45); draw(g, 41.2);
}

// ------------------------------------------------------------------ flame
function flamePath(x, y, h, w, lean) {
  const pts = [], n = 18;
  for (let i = 0; i <= n; i++) { const u = i / n, b = Math.sin(Math.PI * Math.pow(u, 0.62)) * (1 - u * 0.15); pts.push([x + w * 0.5 * b + lean * u * u, y - h * u]); }
  for (let i = n - 1; i >= 1; i--) { const u = i / n, b = Math.sin(Math.PI * Math.pow(u, 0.62)) * (1 - u * 0.15); pts.push([x - w * 0.5 * b + lean * u * u, y - h * u]); }
  return polyPath(pts);
}
function drawFlame(ctx, x, y, s, lean, big, k = 1) {
  if (s <= 0.01) return;
  const h = (big ? 56 : 50) * s * k, w = (big ? 22 : 21) * k * Math.min(1, 0.45 + s * 0.55);
  const o = { dir: -Math.PI / 2, scale: 0.25, tx: x, ty: y };
  fillG(ctx, flamePath(x, y + 4, h * 1.06 + 2, w * 1.16 + 2, lean), '#B9612C', { ...o, tex: 0, alpha: 0.5 });
  fillG(ctx, flamePath(x, y + 3, h, w, lean), '#EC9D3A', { ...o, tex: 0.25 });
  fillG(ctx, flamePath(x, y + 1, h * 0.74, w * 0.68, lean * 0.8), '#F7CB66', { ...o, tex: 0.2 });
  fillG(ctx, flamePath(x, y - 1, h * 0.42, w * 0.38, lean * 0.5), '#FDF4DC', { ...o, tex: 0.1 });
}

// ------------------------------------------------------------------ state: lantern (lifted by its carrying ring, carried up-left out of frame)
const KPATH = mkPath([[585, 985], [584, 930], [578, 850], [556, 770], [500, 700], [400, 650], [250, 610], [60, 580], [-160, 556], [-400, 540]]);   // up first, then left high above the candle
const K_LIFT = 39.97, K_VMAX = 1000, K_A = 0.42, K_D = 0.5;   // ≈37 px/frame on screen at the swap zoom (z 1.12)
const kandilPos = (t) => pathAt(KPATH, travel(t - K_LIFT, KPATH.L, K_VMAX, K_A, K_D));
function kandilAt(t) {
  const s = travel(t - K_LIFT, KPATH.L, K_VMAX, K_A, K_D);
  const b = pathAt(KPATH, s);
  const grip = add(b, K_GRIP);
  // hanging from the ring: a damped pendulum driven by the hand's acceleration (lags, then settles with a small overshoot)
  let rot = 0;
  if (t > K_LIFT) for (let i = 0; i < PEND.length; i++) rot += PEND[i] * swingTarget(t - (i + 0.5) / 30);
  return { s, grip, rot: 0.2 * rot };
}
/** equilibrium hanging angle for the ring's acceleration (radians; + = base swings left) */
function swingTarget(t) {
  if (t <= K_LIFT) return 0;
  const h = 0.06, p0 = kandilPos(t - h), p1 = kandilPos(t), p2 = kandilPos(t + h);
  return Math.atan2((p2[0] - 2 * p1[0] + p0[0]) / (h * h), 6400 - (p2[1] - 2 * p1[1] + p0[1]) / (h * h));
}
/** impulse response of an under-damped oscillator (ω0 5.2 rad/s, ζ 0.32), sampled at 30 Hz, unit DC gain */
const PEND = (() => { const w0 = 5.2, z = 0.32, wd = w0 * Math.sqrt(1 - z * z), out = []; let sum = 0;
  for (let i = 0; i < 40; i++) { const tau = (i + 0.5) / 30, v = Math.exp(-z * w0 * tau) * Math.sin(wd * tau); out.push(v); sum += v; }
  return out.map((v) => v / sum); })();
function kandilState(t) {
  const k = kandilAt(t), k1 = kandilAt(t - 1 / 60), k2 = kandilAt(t + 1 / 60);
  const W2 = (p) => add(k.grip, rot2(sub(p, K_GRIP), k.rot));
  const vel = [(k2.grip[0] - k1.grip[0]) * 30, (k2.grip[1] - k1.grip[1]) * 30];   // world px / s
  const noz = W2(K_NOZ);
  return { ...k, u: k.s / KPATH.L, W2, vel, noz, flame: [noz[0], noz[1] - 30], cen: W2([0, -150]) };   // cen: body centre (kinematics tool)
}
// ------------------------------------------------------------------ state: candle
const C_T0 = 40.3, C_T1 = 40.93;
const CPATH = [CP, [CP[0] + 120, CP[1] - 44], [CL[0] - 120, CL[1] - 44], CL];
function candleBase(t) {
  const e = E.inOutSine(invlerp(C_T0, C_T1, t));
  let b = bez(CPATH, e);
  const land = invlerp(C_T1, C_T1 + 0.12, t);
  if (land > 0 && land < 1) b = [b[0], b[1] + 2.2 * Math.sin(Math.PI * land)];
  return { b, e };
}
/** the compressed "minute": a short ramp-in, then the stub melts down at a steady fast rate (no clock is shown) */
function drainAt(t) {
  const u = invlerp(DRAIN0, T.gibidir, t), a = 0.15;
  return u < a ? (u * u) / (2 * a) / (1 - a / 2) : (u - a / 2) / (1 - a / 2);
}
function candleState(t) {
  const { b: base, e } = candleBase(t);
  const rot = -0.06 * Math.sin(Math.PI * e) + 0.015 * Math.sin(Math.PI * invlerp(C_T1 - 0.05, C_T1 + 0.15, t));
  const W2 = (p) => add(base, rot2(p, rot));
  const b1 = candleBase(t - 1 / 60).b, b2 = candleBase(t + 1 / 60).b;
  const vel = [(b2[0] - b1[0]) * 30, (b2[1] - b1[1]) * 30];
  // the stub is on the shelf and already burning from the first frame (revealed by the camera; it never ignites on screen)
  const drain = drainAt(t);
  const hWax = lerp(WAX0 + 5 * (1 - invlerp(T.revA, DRAIN0, t)), WAX1, drain);
  const wv = env(t, T.sonecek - 0.04, T.sonecek + 0.85, 0.1, 0.4);                  // "sönecek" waver
  const wob = 0.5 + 0.5 * Math.sin(t * 17.3) * Math.cos(t * 6.1 + 0.7);
  const gut = seg(t, T.gibidir - 0.95, T.gibidir, E.inSine);                        // the wick drowning in the pool: guttering
  const gn = 0.5 + 0.5 * noise1(t * 11.3, 91);
  const flare = 1 + 0.2 * env(t, T.gibidir, T.gibidir + 0.13, 0.05, 0.07, E.inOutSine);   // last flare, then out by scale
  const die = seg(t, T.gibidir + 0.08, T.gibidir + 0.21, E.inCubic);
  const flick = 1 + 0.035 * noise1(t * 3.1, 77) - wv * 0.5 * wob - gut * 0.32 * gn;
  const fs = Math.max(0, flick * (1 - 0.12 * drain) * flare * (1 - die));
  // light on the wall and shelf: follows the flame (its flicker), weakens as the stub burns down, goes with the flame
  const out = seg(t, T.gibidir + 0.06, T.gibidir + 0.24, E.inOutSine);
  const I = Math.max(0, (1 + 0.06 * noise1(t * 3.1, 77) - 0.25 * wv * wob - 0.22 * gut * gn) * (1 - 0.3 * drain) * (1 + 0.5 * (flare - 1)) * (1 - out));
  const wick = W2([0, Y_SOCK - hWax - 5]);
  const ember = env(t, T.gibidir + 0.16, T.gibidir + 0.62, 0.05, 0.3);
  return { base, e, rot, W2, vel, drain, hWax, wv, wob, gut, fs, I, wick, ember, flame: [wick[0], wick[1] - 17 * Math.max(fs, 0.3)], cen: W2(C_CEN) };
}

// ------------------------------------------------------------------ light: a soft physical falloff on the wall and on the shelf top
// Each source s = { c: flame centre (world), d0: effective distance to the wall, I: intensity, ay }. Its illuminance on the
// wall E(r) = (1 + (r/d0)²)^-1.5 is a smooth bell with no edge; I·E is mapped through three overlapping smooth bands onto
// the pre-lit copies of the wall (plum → rose → warm). No discs, rings, bands, bloom or rays. The shelf top under each
// light gets its own flatter falloff (a horizontal surface under the flame), and nothing is lit below the shelf top.
const fallE = (r, d0) => Math.pow(1 + (r / d0) * (r / d0), -1.5);
const sstep = (a, b, x) => smooth01(clamp((x - a) / (b - a)));
let LM = null;
function blitLevel(ctx, li, cam, box) {
  setCam(ctx, cam);
  const x0 = Math.max(BG.x0, box[0]), y0 = Math.max(BG.y0, box[1]), x1 = Math.min(BG.x0 + BG.w, box[2]), y1 = Math.min(BG.y0 + BG.h, box[3]);
  if (x1 <= x0 || y1 <= y0) return;
  ctx.drawImage(wallSprite(li), (x0 - BG.x0) * BG.s, (y0 - BG.y0) * BG.s, (x1 - x0) * BG.s, (y1 - y0) * BG.s, x0, y0, x1 - x0, y1 - y0);
}
/** a radial gradient (unit circle) whose alpha follows smoothstep(lo, hi, I·E(r)) out to rMax */
function bellGrad(g, I, d0, rMax, lo, hi) {
  const gr = g.createRadialGradient(0, 0, 0, 0, 0, 1), N = 16;
  for (let i = 0; i <= N; i++) { const u = i / N; gr.addColorStop(u, `rgba(255,255,255,${sstep(lo, hi, I * fallE(u * rMax, d0)).toFixed(4)})`); }
  return gr;
}
const SHELF_T = 972;                        // shelf top face: y 972 → LIGHT_Y
function drawLighting(ctx, cam, srcs) {
  const vis = visRect(cam);
  ctx.save(); blitLevel(ctx, 0, cam, vis); ctx.restore();
  if (!srcs.length) return;
  if (!LM) LM = new OffscreenCanvas(W, H);
  const g = LM.getContext('2d');
  const yCut = toScreen(cam, [0, LIGHT_Y])[1], yShelf = toScreen(cam, [0, SHELF_T])[1];
  for (let L = 1; L <= 3; L++) {
    const [lo, hi] = L_BANDS[L - 1];
    const list = []; let bx0 = 1e9, by0 = 1e9, bx1 = -1e9, by1 = -1e9;
    for (const s of srcs) {
      if (s.I <= lo * 1.01) continue;
      const rMax = s.d0 * Math.sqrt(Math.pow(s.I / lo, 2 / 3) - 1);             // where I·E falls to the band's low end
      const sc = toScreen(cam, s.c), rx = rMax * cam.z, ry = rx * (s.ay || 1);
      // shelf top: the flame stands h above it; a flatter, wider falloff along the shelf
      const h = Math.max(30, SHELF_T - s.c[1]), rT = h * Math.sqrt(Math.pow(s.I * 1.15 / lo, 2 / 3) - 1);
      list.push({ s, rMax, sc, rx, ry, h, rT });
      bx0 = Math.min(bx0, sc[0] - Math.max(rx, rT * cam.z)); bx1 = Math.max(bx1, sc[0] + Math.max(rx, rT * cam.z)); by0 = Math.min(by0, sc[1] - ry); by1 = Math.max(by1, sc[1] + ry);
    }
    if (!list.length) continue;
    bx0 = Math.max(0, Math.floor(bx0)); by0 = Math.max(0, Math.floor(by0)); bx1 = Math.min(W, Math.ceil(bx1)); by1 = Math.min(H, Math.ceil(Math.max(by1, yCut)), Math.ceil(yCut));
    if (bx1 <= bx0 || by1 <= by0) continue;
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(bx0, by0, bx1 - bx0, by1 - by0);
    g.save(); g.beginPath(); g.rect(bx0, by0, bx1 - bx0, Math.max(0, Math.min(by1, yCut) - by0)); g.clip();
    g.globalCompositeOperation = 'lighter';
    for (const q of list) {                                                      // wall pools
      g.setTransform(q.rx, 0, 0, q.ry, q.sc[0], q.sc[1]); g.fillStyle = bellGrad(g, q.s.I, q.s.d0, q.rMax, lo, hi); g.fillRect(-1, -1, 2, 2);
    }
    g.setTransform(1, 0, 0, 1, 0, 0); g.beginPath(); g.rect(bx0, yShelf, bx1 - bx0, Math.max(0, yCut - yShelf)); g.clip();
    for (const q of list) {                                                      // the shelf top under each light
      const rx = q.rT * cam.z, cy = (yShelf + yCut) / 2;
      g.setTransform(rx, 0, 0, rx, q.sc[0], cy);
      g.fillStyle = bellGrad(g, q.s.I * 1.15, q.h, q.rT, lo, hi); g.fillRect(-1, -1, 2, 2);
    }
    g.restore();
    g.save(); g.globalCompositeOperation = 'source-in';
    const wb = [cam.x + (bx0 - W / 2) / cam.z, cam.y + (by0 - H / 2) / cam.z, cam.x + (bx1 - W / 2) / cam.z, cam.y + (by1 - H / 2) / cam.z];
    blitLevel(g, L, cam, [wb[0] - 2, wb[1] - 2, wb[2] + 2, wb[3] + 2]);
    g.restore();
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(LM, bx0, by0, bx1 - bx0, by1 - by0, bx0, by0, bx1 - bx0, by1 - by0); ctx.restore();
  }
}
/** the lantern's solid cap blocks the light going up: a soft-edged shadow wedge on the wall above it (it widens upward
 * from the cornice along the rays from the flame; the penumbra widens with distance). It returns the wall to its unlit
 * copy, so it only shows where the light falls, and it moves and tilts with the lantern. */
function drawCapShadow(ctx, cam, K, I) {
  if (I <= 0.01) return;
  const g = LM.getContext('2d'), F = [0, K_NOZ[1] - 30];
  const wedges = [];
  for (let i = 0; i < 12; i++) {           // a very wide penumbra (the wall is close, the flame and glass are broad): no hard edge, no "beams"
    const sp = 0.15 + 0.22 * i, P = [];
    for (const sd of [-1, 1]) { const e = [sd * (40 + 1.6 * i), -201], d = [(e[0] - F[0]) * sp, e[1] - F[1]]; P.push(e, add(e, d, 7)); }
    wedges.push([P[0], P[2], P[3], P[1]].map((q) => toScreen(cam, K.W2(q))));
  }
  let bx0 = 1e9, by0 = 1e9, bx1 = -1e9, by1 = -1e9;
  for (const w of wedges) for (const [x, y] of w) { bx0 = Math.min(bx0, x); by0 = Math.min(by0, y); bx1 = Math.max(bx1, x); by1 = Math.max(by1, y); }
  const yCut = toScreen(cam, [0, LIGHT_Y])[1];
  bx0 = Math.max(0, Math.floor(bx0)); by0 = Math.max(0, Math.floor(by0)); bx1 = Math.min(W, Math.ceil(bx1)); by1 = Math.min(H, Math.ceil(by1), Math.floor(yCut));
  if (bx1 <= bx0 || by1 <= by0) return;
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(bx0, by0, bx1 - bx0, by1 - by0);
  g.save(); g.beginPath(); g.rect(bx0, by0, bx1 - bx0, by1 - by0); g.clip(); g.globalCompositeOperation = 'lighter'; g.fillStyle = 'rgba(255,255,255,0.062)';
  for (const w of wedges) { g.beginPath(); g.moveTo(w[0][0], w[0][1]); for (let i = 1; i < 4; i++) g.lineTo(w[i][0], w[i][1]); g.closePath(); g.fill(); }
  g.globalCompositeOperation = 'source-in';
  const wb = [cam.x + (bx0 - W / 2) / cam.z, cam.y + (by0 - H / 2) / cam.z, cam.x + (bx1 - W / 2) / cam.z, cam.y + (by1 - H / 2) / cam.z];
  blitLevel(g, 0, cam, [wb[0] - 2, wb[1] - 2, wb[2] + 2, wb[3] + 2]);
  g.restore();
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = I; ctx.drawImage(LM, bx0, by0, bx1 - bx0, by1 - by0, bx0, by0, bx1 - bx0, by1 - by0); ctx.restore();
}
/** smooth light level (0..1) at a world point, matching the wall falloff (used to tint hands, sleeves, wax) */
function lightAt(p, srcs) {
  let L = 0;
  for (const s of srcs) { const d = Math.hypot(p[0] - s.c[0], (p[1] - s.c[1]) / (s.ay || 1)); L += s.I * fallE(d, s.d0); }
  L = clamp(L * 1.1);
  if (p[1] > LIGHT_Y) L *= 0.35;
  return L;
}
const smooth01 = (x) => x * x * (3 - 2 * x);

// ------------------------------------------------------------------ candle stub on its tin holder (tinted by local light; it melts down)
const tintW = (c, L, k = 0.78) => css(mix(c, '#4A4560', (1 - L) * k));
const holderPath = () => { const p = rough(crPts(HOLDER_PTS, true, 6), { amp: 0.6, seed: 70, step: 2 }); p.addPath(polyPath([[-CW - 5, -9], [CW + 5, -9], [CW + 6, Y_SOCK + 1], [-CW - 6, Y_SOCK + 1]])); return p; };
function drawCandle(ctx, t, Cd, Lc, kSide) {
  const { rot, base } = Cd;
  ctx.save();
  ctx.translate(base[0], base[1]); ctx.rotate(rot);
  fillG(ctx, polyPath(ellipsePts(0, 1, 62, 6, 30)), '#120E18', { tex: 0, alpha: 0.45 });
  ctx.drawImage(saucerSprite(), SSPR.x0, SSPR.y0, SSPR.w, SSPR.h);
  if (Lc < 0.98) fillG(ctx, holderPath(), '#2E2840', { tex: 0, alpha: (1 - Lc) * 0.6 });
  const h = Cd.hWax, y0 = Y_SOCK + 1, y1 = Y_SOCK - h;
  const L = [], Rr = [];
  for (let y = y0; y >= y1; y -= 5) { L.push([-CW + 0.9 * noise1(y * 0.06, 81), y]); Rr.push([CW + 0.9 * noise1(y * 0.06, 82), y]); }
  L.push([-CW, y1]); Rr.push([CW, y1]);
  const wax = polyPath(L.concat(Rr.reverse()));
  fillG(ctx, wax, tintW('#EDE2C6', Lc), { tex: 0.35, dir: Math.PI / 2, scale: 0.3 });
  ctx.save(); ctx.clip(wax);
  // shade on the side away from the strongest light (kSide: +1 = lantern on the right → shade on the left)
  const shX = kSide > 0 ? [-CW - 3, -CW + 9] : [CW - 9, CW + 3];
  fillG(ctx, polyPath([[shX[0], y0 + 2], [shX[1], y0 + 2], [shX[1] + (kSide > 0 ? -1.5 : 1.5), y1 - 2], [shX[0], y1 - 2]]), tintW('#C9B894', Lc), { tex: 0.3, dir: Math.PI / 2, scale: 0.3 });
  const hiX = kSide > 0 ? [CW - 7, CW - 3] : [-CW + 3, -CW + 7];
  fillG(ctx, polyPath([[hiX[0], y0], [hiX[1], y0], [hiX[1], y1 + 6], [hiX[0], y1 + 6]]), tintW('#FBF4E3', Lc), { tex: 0.2, dir: Math.PI / 2, scale: 0.3, alpha: 0.9 });
  // the flame shows through the soft top of the wax
  if (Cd.fs > 0.05) fillG(ctx, rough([[-CW - 2, y1 - 2], [CW + 2, y1 - 2], [CW + 2, y1 + 18], [-CW - 2, y1 + 24]], { amp: 1.6, seed: 83 }), '#F9DFA6', { tex: 0.2, alpha: 0.5 * clamp(Cd.fs) });
  if (Lc < 0.6) fillG(ctx, polyPath([[CW - 2.5, y0], [CW + 1, y0], [CW + 1, y1], [CW - 2.5, y1]]), '#8D88B0', { tex: 0, alpha: (0.6 - Lc) * 0.6 });
  ctx.restore();
  // melted top (a shallow pool around the wick), runs of wax down the sides, wax spilling onto the socket lip as it ends
  fillG(ctx, polyPath(ellipsePts(0, y1, CW + 0.5, 4.2, 20)), tintW('#F6EEDB', Lc), { tex: 0.15 });
  fillG(ctx, polyPath(ellipsePts(0.5, y1 + 0.6, CW - 5, 2.6, 16)), tintW('#D6C59F', Lc), { tex: 0.1 });
  const dr = Cd.drain;
  const run = (x0, x1, l, seed) => fillG(ctx, polyPath(crPts([[x0, y1 + 2], [x1, y1 + 2], [x1 - 0.4, y1 + l], [(x0 + x1) / 2, y1 + l + 3], [x0 + 0.3, y1 + l]], true, 5)), tintW(seed % 2 ? '#F6EEDB' : '#E3D6B6', Lc), { tex: 0.15 });
  run(-CW - 1.5, -CW + 4, Math.min(h + 2, 8 + 30 * dr), 1);
  run(CW - 5, CW + 1.2, Math.min(h + 2, 5 + 18 * dr), 2);
  if (dr > 0.35) run(-3, 2, Math.min(h + 2, 4 + 26 * (dr - 0.35)), 3);
  const spill = seg(dr, 0.55, 1, E.inOutSine);
  if (spill > 0.01) {
    fillG(ctx, polyPath(ellipsePts(-1, Y_SOCK + 0.5, CW + 3 + 4 * spill, 2.6 + 1.2 * spill, 20)), tintW('#EFE5CC', Lc), { tex: 0.15, alpha: 0.95 });
    fillG(ctx, polyPath(crPts([[-CW - 4, Y_SOCK + 1], [-CW + 1, Y_SOCK + 1], [-CW - 0.5, Y_SOCK + 3 + 9 * spill], [-CW - 2.5, Y_SOCK + 5 + 9 * spill], [-CW - 4, Y_SOCK + 3 + 9 * spill]], true, 5)), tintW('#E8DCC0', Lc), { tex: 0.1 });
  }
  strokeG(ctx, [[0, y1 + 1], [0.5, y1 - 3], [1.6, y1 - 7]], 2.8, '#2E241F', { tex: 0, taper: false });
  ctx.restore();
}

// ------------------------------------------------------------------ hands (rig.js colours; one person off-frame left)
const SKIN = '#CC9670', SKIN_SH = '#A9724F', SKIN_HI = '#DDAA84', SHIRT = '#F1E9D6', SHIRT_SH = '#D3C6AE', DUSK = '#2B2442';   // rig.js skin / cream shirt
// hand-local px: origin = wrist, +x toward the fingertips, +y = palm side
const H_OPEN = resampleN([[-4, -21], [26, -24], [52, -23], [78, -20], [100, -15], [116, -8], [121, 0], [117, 7], [102, 11], [82, 13], [62, 17], [48, 24], [28, 26], [8, 24], [-4, 21]], 48);
const H_GRIP = resampleN([[-4, -21], [26, -24], [50, -25], [68, -22], [80, -13], [85, 0], [83, 14], [75, 25], [62, 31], [48, 30], [34, 27], [16, 25], [-4, 21]], 48);
const H_HOLD = resampleN([[-4, -21], [26, -23], [52, -22], [78, -19], [97, -14], [109, -6], [113, 3], [109, 11], [97, 14], [80, 14], [62, 17], [48, 24], [28, 26], [8, 24], [-4, 21]], 48);
const H_RELAX = resampleN([[-4, -21], [26, -23], [52, -23], [74, -19], [90, -11], [96, 0], [92, 11], [80, 17], [64, 21], [48, 25], [28, 26], [8, 24], [-4, 21]], 48);
const HANDS = {
  k: { closed: H_GRIP, thumbO: [[12, 14], [30, 30], [44, 38]], thumbC: [[12, 12], [40, 14], [63, 9]], gp: [70, 13] },
  c: { closed: H_HOLD, thumbO: [[12, 14], [30, 30], [44, 38]], thumbC: [[14, 16], [40, 30], [66, 31]], gp: [92, 14] },
};
const handF = (w, ang, side) => { const ux = Math.cos(ang), uy = Math.sin(ang), nx = -uy * side, ny = ux * side; return (q) => [w[0] + ux * q[0] + nx * q[1], w[1] + uy * q[0] + ny * q[1]]; };
const skinT = (c, L, far) => css(mix(mix(c, '#E8B07C', 0.18 * L), DUSK, 0.48 - 0.3 * L + (far ? 0.06 : 0)));
// the man's cream shirt, tinted by the scene light: clearly cream where the lamp reaches it, a muted cream-grey in the dark
const SHIRT_DARK = '#3A2E3D';
const shirtT = (c, L, far) => css(mix(mix(c, '#F2C796', 0.28 * L), SHIRT_DARK, 0.47 - 0.36 * L + (far ? 0.04 : 0)));
function drawHandBack(ctx, F, H, gk, L, far, seed, ang, rel = 0) {
  const pts = H_OPEN.map((q, i) => { const c = H.closed[i], r = H_RELAX[i]; const x = lerp(q[0], c[0], gk), y = lerp(q[1], c[1], gk); return F([lerp(x, r[0], rel), lerp(y, r[1], rel)]); });
  const hp = rough(pts, { amp: 0.7, seed: seed + 3, step: 3 });
  fillG(ctx, hp, skinT(SKIN, L, far), { tex: 0.3, dir: ang, scale: 0.35, tx: pts[0][0], ty: pts[0][1] });
  ctx.save(); ctx.clip(hp);
  // palm-side shade and back-of-hand light (flat tones)
  const sh = [[-6, 12], [90, 8], [90, 40], [-6, 40]].map(F);
  fillG(ctx, rough(sh, { amp: 1, seed: seed + 4 }), skinT(SKIN_SH, L, far), { tex: 0.2, alpha: 0.8 });
  const hi = [[4, -22], [70, -24], [70, -14], [4, -12]].map(F);
  fillG(ctx, rough(hi, { amp: 0.8, seed: seed + 5 }), skinT(SKIN_HI, L, far), { tex: 0.15, alpha: 0.7 });
  // finger separations
  const fp = new Path2D();
  if (H === HANDS.k) { for (let k = 0; k < 3; k++) { const x = 57 + k * 9; polyPath(capsule(F([x, 2]), F([x + 3, 27]), 2, 1.5, 4), fp); } }
  else { for (let k = 0; k < 3; k++) { const y = -9 + k * 7; polyPath(capsule(F([64, y]), F([lerp(112, 106, gk), y + 2]), 1.7, 1.3, 4), fp); } }
  fillG(ctx, fp, skinT(SKIN_SH, L, far), { tex: 0, alpha: 0.8 * (H === HANDS.k ? clamp((gk - 0.3) / 0.4) : 1) });
  ctx.restore();
}
const THUMB_RELAX = [[12, 14], [34, 22], [54, 22]];
function drawThumb(ctx, F, H, gk, L, far, seed, rel = 0) {
  const q = H.thumbO.map((a, i) => { const x = lerp(a[0], H.thumbC[i][0], gk), y = lerp(a[1], H.thumbC[i][1], gk); return F([lerp(x, THUMB_RELAX[i][0], rel), lerp(y, THUMB_RELAX[i][1], rel)]); });
  const pts = crPts(q, false, 6);
  strokeG(ctx, pts, (u) => lerp(24, 18, u) * (1 - 0.2 * Math.pow(u, 6)), skinT(SKIN_SH, L * 0.6, far), { tex: 0, taper: false, seed: seed + 1 });
  strokeG(ctx, pts, (u) => lerp(20, 14, u) * (1 - 0.25 * Math.pow(u, 6)), skinT(SKIN, L, far), { tex: 0.2, taper: false, seed });
  const tip = pts[pts.length - 1], pre = pts[pts.length - 4];
  const d = nrm(sub(tip, pre));
  fillG(ctx, polyPath(ellipsePts(tip[0] - d[0] * 4, tip[1] - d[1] * 4, 4.2, 3, 10, Math.atan2(d[1], d[0]))), skinT(SKIN_HI, L, far), { tex: 0, alpha: 0.65 });
}
/** sleeve: one tapered Bézier ribbon from an off-frame anchor to the cuff, in 3 flat light steps, with a shade side, a warm rim and a cuff band */
/** shoulder → elbow → cuff as two straight bones joined by a rounded elbow (quadratic fillet) */
function elbowLine(A, E, C, r) {
  const u1 = nrm(sub(E, A)), u2 = nrm(sub(C, E));
  const r1 = Math.min(r, len(sub(E, A)) * 0.4), r2 = Math.min(r, len(sub(C, E)) * 0.4);
  const P1 = add(E, u1, -r1), P2 = add(E, u2, r2), out = [A];
  for (let i = 0; i <= 10; i++) { const s = i / 10, v = 1 - s; out.push([v * v * P1[0] + 2 * v * s * E[0] + s * s * P2[0], v * v * P1[1] + 2 * v * s * E[1] + s * s * P2[1]]); }
  out.push(C);
  return out;
}
/** evenly spaced (arc length) samples along an open polyline: n+1 points */
function resampleOpen(P, n) {
  const acc = [0]; for (let i = 1; i < P.length; i++) acc.push(acc[i - 1] + len(sub(P[i], P[i - 1])));
  const L = acc[acc.length - 1], out = []; let j = 1;
  for (let k = 0; k <= n; k++) {
    const s = (L * k) / n; while (j < P.length - 1 && acc[j] < s) j++;
    const u = (s - acc[j - 1]) / ((acc[j] - acc[j - 1]) || 1); out.push([lerp(P[j - 1][0], P[j][0], u), lerp(P[j - 1][1], P[j][1], u)]);
  }
  return out;
}
function drawSleeve(ctx, A, cuff, dirC, srcs, far, seed, bend, E = null) {
  const D = len(sub(cuff, A));
  const N = 26, nor = [];
  let pts = [];
  if (E) pts = resampleOpen(elbowLine(A, E, cuff, 58), N);          // two-bone arm with a visible, rounded elbow
  else {
    const P2 = add(cuff, dirC, -D * 0.4);
    const dA = rot2(nrm(sub(P2, A)), bend), P1 = add(A, dA, D * 0.3);
    for (let i = 0; i <= N; i++) pts.push(bez([A, P1, P2, cuff], i / N));
  }
  for (let i = 0; i <= N; i++) { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(N, i + 1)]; const tn = nrm(sub(b, a)); nor.push([-tn[1], tn[0]]); }
  const wA = 56, wC = 26;
  const wd = (u) => lerp(wA, wC, Math.pow(u, 0.75));
  const fl = srcs.length ? srcs.reduce((b, s) => (len(sub(s.c, cuff)) < len(sub(b.c, cuff)) ? s : b)).c : [cuff[0] + 100, cuff[1] - 100];
  const litSide = (nor[N][0] * (fl[0] - cuff[0]) + nor[N][1] * (fl[1] - cuff[1])) > 0 ? 1 : -1;
  const strip = (i0, i1, f0, f1) => { const l = [], r = []; for (let i = i0; i <= i1; i++) { const w = wd(i / N); l.push(add(pts[i], nor[i], w * f0)); r.push(add(pts[i], nor[i], w * f1)); } return l.concat(r.reverse()); };
  const sections = [[0, 13], [12, 21], [20, N]];
  const dir = Math.atan2(cuff[1] - A[1], cuff[0] - A[0]);
  for (let k = 0; k < 3; k++) {
    const [i0, i1] = sections[k], mid = pts[(i0 + i1) >> 1];
    const L = lightAt(mid, srcs);
    const body = rough(strip(i0, i1, 1, -1), { amp: 1.4, seed: seed + k, step: 5 });
    fillG(ctx, body, shirtT(SHIRT, L, far), { tex: 0.42, dir, scale: 0.42, tx: A[0], ty: A[1] });
    fillG(ctx, rough(strip(i0, i1, -litSide * 1, -litSide * 0.3), { amp: 1, seed: seed + 10 + k, step: 5 }), shirtT(SHIRT_SH, L * 0.7, far), { tex: 0.3, dir, alpha: 0.9 });
    if (L > 0.05) fillG(ctx, rough(strip(i0, i1, litSide * 1, litSide * 0.72), { amp: 0.7, seed: seed + 20 + k, step: 5 }), '#E3B98C', { tex: 0.2, dir, alpha: 0.5 * L });
  }
  // soft folds: two short creases (with an elbow: fanning out from the inner side of the elbow)
  if (E) {
    let ie = 0, best = 1e9; for (let i = 0; i <= N; i++) { const dd = len(sub(pts[i], E)); if (dd < best) { best = dd; ie = i; } }
    const inner = nrm(sub(lerp2(A, cuff, 0.5), E)), si = (nor[ie][0] * inner[0] + nor[ie][1] * inner[1]) > 0 ? 1 : -1, w = wd(ie / N);
    for (const [di, l, k] of [[-2, 0.55, -0.5], [1, 0.62, 0.35], [3, 0.4, 0.7]]) {
      const i = clamp(ie + di, 0, N), a = add(pts[i], nor[i], si * w * 0.92), tg = nrm(sub(pts[Math.min(N, i + 1)], pts[Math.max(0, i - 1)]));
      const b = add(add(pts[i], nor[i], si * w * (0.92 - l)), tg, k * w * 0.5);
      fillG(ctx, polyPath(capsule(a, b, 2, 0.8, 4)), shirtT(SHIRT_SH, lightAt(pts[i], srcs) * 0.6, far), { tex: 0, alpha: 0.8 });
    }
  } else for (const [u, l] of [[0.55, 0.5], [0.72, 0.42]]) {
    const i = Math.round(u * N), w = wd(u);
    const a = add(pts[i], nor[i], -litSide * w * 0.9), b = add(add(pts[i], nor[i], -litSide * w * (0.9 - l)), sub(pts[Math.min(N, i + 2)], pts[i]), 0.6);
    fillG(ctx, polyPath(capsule(a, b, 1.8, 0.8, 4)), shirtT(SHIRT_SH, lightAt(pts[i], srcs) * 0.6, far), { tex: 0, alpha: 0.75 });
  }
  // cuff band
  const Lc = lightAt(cuff, srcs);
  fillG(ctx, rough(strip(N - 3, N, 1.06, -1.06), { amp: 0.6, seed: seed + 30, step: 3 }), shirtT(SHIRT_SH, Lc, far), { tex: 0.25, dir: dir + Math.PI / 2 });
}
/** whole arm in two layers: 'back' (sleeve + palm/fingers, under the object) and 'front' (thumb over the object) */
function drawArm(ctx, layer, A, w, ang, side, H, gk, srcs, far, seed, bend, rel = 0, E = null) {
  const F = handF(w, ang, side);
  const L = lightAt(F([60, 0]), srcs);
  if (layer === 'back') {
    const dirC = [Math.cos(ang), Math.sin(ang)];
    drawSleeve(ctx, A, add(w, dirC, 3), dirC, srcs, far, seed, bend, E);
    drawHandBack(ctx, F, H, gk, L, far, seed, ang, rel);
  } else drawThumb(ctx, F, H, gk, L, far, seed + 7, rel);
}

// ------------------------------------------------------------------ arms: choreography
const ANG_K = 0.86, ANG_C = -0.1;
const A_FAR = [116, 372], A_NEAR = [-118, 1102];          // A_FAR: the far shoulder at the grip, hidden behind the drape
const L_UP = 330, L_FORE = 190;                              // far arm bones (shoulder anchor → elbow → wrist), world px
/** two-bone arm with fixed lengths (shoulder A → elbow → wrist w); the elbow bends upward (above the A→w line) */
function armIK(A, w) {
  let v = sub(w, A), dl = len(v);
  const dMax = 0.995 * (L_UP + L_FORE);
  if (dl > dMax) { A = add(w, nrm(v), -dMax); v = sub(w, A); dl = dMax; }         // the (hidden) shoulder follows the hand
  const u = nrm(v), n = [u[1], -u[0]], dd = Math.max(dl, L_UP - L_FORE + 30);
  const a = (L_UP * L_UP - L_FORE * L_FORE + dd * dd) / (2 * dd), h = Math.sqrt(Math.max(0, L_UP * L_UP - a * a));
  return { A, E: add(add(A, u, (a * dl) / dd), n, h) };
}
const angOf = (v) => Math.atan2(v[1], v[0]);
const wrapPi = (a) => Math.atan2(Math.sin(a), Math.cos(a));
function farArm(t, K) {
  const inn = seg(t, 39.35, 39.88, E.inOutCubic);
  if (inn <= 0) return null;
  const settle = 0.035 * Math.sin(Math.PI * clamp((inn - 0.82) / 0.18));          // the reach slows into the ring
  const gk = seg(t, 39.83, 39.97, E.inOutSine);
  const gWorld = K.W2(K_GRIP);
  const angG = ANG_K + K.rot * 0.7;                                               // hand angle on the ring
  const H = HANDS.k, off = handF([0, 0], angG, 1)(H.gp);
  const wGrip = sub(gWorld, off);
  const d = clamp(1 - inn - settle);                                              // 1 = fully out, 0 = at the ring
  const path = [[0, 0], [-110, -60], [-300, -240], [-460, -470]];                 // curved approach from the upper left (emerges from behind the drape)
  const w = add(wGrip, bez(path, d));
  const A0 = add(A_FAR, sub(gWorld, add(KP, K_GRIP)));                            // shoulder at the grip (travels with the carry)
  const V0 = sub(wGrip, A0);
  // during the reach the whole (slightly more bent) arm swings in from behind the drape along a steeper line
  const phi = angOf(V0) + 0.35 * E.inOutSine(d), lam = len(V0) * (1 - 0.06 * d);
  const { A, E: EL } = armIK(sub(w, [Math.cos(phi) * lam, Math.sin(phi) * lam]), w);
  // the hand follows the forearm during the reach (straight wrist), and is exactly on the ring once there
  const foreG = angOf(sub(wGrip, armIK(A0, wGrip).E));
  const ang = angG + 0.9 * wrapPi(angOf(sub(w, EL)) - foreG) * smooth01(clamp(d * 4));
  return { A, E: EL, w, ang, gk, H };
}
function nearArm(t, Cd) {
  const inn = seg(t, 39.55, 40.12, E.inOutCubic);
  const back = seg(t, C_T1 + 0.03, C_T1 + 0.31, E.inOutCubic);
  if (inn <= 0 || back >= 1) return null;
  const settle = 0.035 * Math.sin(Math.PI * clamp((inn - 0.82) / 0.18));
  const gk = seg(t, 40.08, 40.22, E.inOutSine);
  const rel = seg(t, C_T1 - 0.02, C_T1 + 0.12, E.inOutSine);                     // lets go: fingers curl softly
  const ang = ANG_C + Cd.rot * 0.8 + 0.35 * (1 - inn) + 0.06 * back;
  const H = HANDS.c, F0 = handF([0, 0], ang, -1), off = F0(H.gp);
  const sp = Cd.W2([-20, 2]);                                                       // under the saucer's left half
  const wHold = sub(sp, off);
  const d = 1 - inn - settle;
  const path = [[0, 0], [-90, 50], [-250, 120], [-400, 170]];
  const carry = Cd.e;
  const A0 = add(A_NEAR, [-20 * carry, 22 * carry]);
  const toA = nrm(add(nrm(sub(A0, wHold)), [-1, -0.25]));
  const o = add(bez(path, clamp(d)), toA, 470 * back);
  const w = add(wHold, o);
  const A = add(add(A0, bez(path, clamp(d)), 0.55), toA, 300 * back);
  return { A, w, ang, gk, H, rel };
}

// ------------------------------------------------------------------ dashed gouache arrows (annotation layer: on top, dark under-stroke)
function drawArrow(ctx, P, prog, alpha, seed) {
  if (prog <= 0 || alpha <= 0.01) return;
  const N = 100, pts = [], acc = [0]; let tot = 0;
  for (let i = 0; i <= N; i++) { pts.push(bez(P, i / N)); if (i) { tot += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); acc.push(tot); } }
  const L = tot * prog, dash = 24, gap = 15, col = '#F6E6B8', under = '#2B2442';
  const at = (s) => { let i = 1; while (i < acc.length - 1 && acc[i] < s) i++; const u = (s - acc[i - 1]) / ((acc[i] - acc[i - 1]) || 1); return [lerp(pts[i - 1][0], pts[i][0], u), lerp(pts[i - 1][1], pts[i][1], u)]; };
  const headLen = 30, hk = clamp((prog - 0.82) / 0.18);
  const dp = new Path2D(), up = new Path2D();
  const Lb = L - headLen * 0.75 * hk;
  for (let s = 0, k = 0; s < Lb - 4; s += dash + gap, k++) {
    const s1 = Math.min(s + dash, Lb - 2); if (s1 <= s + 3) break;
    const a = at(s + 3), b = at(s1 - 3);
    polyPath(roughen(capsule(a, b, 5, 5, 6), { amp: 0.6, seed: seed + k, step: 2.5 }), dp);
    polyPath(capsule(add(a, [1.5, 2.5]), add(b, [1.5, 2.5]), 8, 8, 6), up);
  }
  let head = null, headU = null;
  if (hk > 0) {
    const tip = at(L), bk = at(Math.max(0, L - 14)); const an = Math.atan2(tip[1] - bk[1], tip[0] - bk[0]);
    const l = headLen * E.outBackSoft(hk), wv = l * 0.62;
    const ux = Math.cos(an), uy = Math.sin(an);
    const tri = [[tip[0] + ux * 4, tip[1] + uy * 4], [tip[0] - ux * l - uy * wv, tip[1] - uy * l + ux * wv], [tip[0] - ux * l * 0.72, tip[1] - uy * l * 0.72], [tip[0] - ux * l + uy * wv, tip[1] - uy * l - ux * wv]];
    head = rough(tri, { amp: 0.8, seed: seed + 60, step: 3 });
    headU = polyPath(tri.map((q) => add(q, [1.5, 2.5])).map((q, i) => i === 2 ? q : add(q, [(q[0] - tip[0]) * 0.12, (q[1] - tip[1]) * 0.12])));
  }
  ctx.save(); ctx.globalAlpha *= alpha;
  fillG(ctx, up, under, { tex: 0, alpha: 0.5 });
  if (headU) fillG(ctx, headU, under, { tex: 0, alpha: 0.5 });
  fillG(ctx, dp, col, { tex: 0.2 });
  if (head) fillG(ctx, head, col, { tex: 0.2 });
  ctx.restore();
}

// ------------------------------------------------------------------ smoke
function drawSmoke(ctx, t, wick) {
  // a thin, nearly straight wisp from the wick, thinning and fading as it rises (no curls, no puffs)
  const s = invlerp(T.gibidir + 0.15, T.gibidir + 1.05, t);
  if (s <= 0 || s >= 1) return;
  const L = 300 * E.outCubic(Math.min(1, s * 1.3)), s0 = 170 * E.inQuad(s), pts = [];
  const sx = (d) => wick[0] + (0.6 + d * 0.022) * Math.sin(d * 0.026 - t * 1.3) + d * 0.025;
  for (let d = s0; d <= L; d += 5) pts.push([sx(d), wick[1] - d]);
  const fade = 1 - E.inQuad(s);
  if (pts.length >= 3) {
    strokeG(ctx, pts, (u) => lerp(3.6, 1.6, u), '#A69EB6', { tex: 0.2, alpha: 0.75 * fade, seed: 9, taper: false, wobble: 0.05 });
    strokeG(ctx, pts.map(([x, y]) => [x - 0.6, y]), (u) => lerp(1.4, 0.7, u), '#D2CBDD', { tex: 0, alpha: 0.55 * fade, seed: 10, taper: false, wobble: 0.05 });
  }
}

// ------------------------------------------------------------------ foreground drape (top-left, its own parallax layer k = 1.3)
// Designed in screen px at the REF camera; it slides in during the pull-out, frames the two-lamp shot, hides the far
// arm's shoulder and the departing kandil, and slides out during the final push-in.
const KF = 1.3;
const DR = { x0: -80, y0: -80, w: 420, h: 1140, s: 1.15 };
const camFg = (c) => ({ x: REF.x + (c.x - REF.x) * KF, y: REF.y + (c.y - REF.y) * KF, z: REF.z * Math.pow(c.z / REF.z, KF) });
const DRAPE_EDGE = [[264, -80], [254, 30], [233, 150], [202, 285], [160, 410], [117, 494], [104, 514], [112, 566], [100, 690], [66, 820], [22, 958], [-80, 1060]];   // a little fuller above the tie-back (hides more of the far upper arm)
function paintDrape(g) {
  g.save(); g.scale(DR.s, DR.s); g.translate(-DR.x0, -DR.y0);
  const edge = crPts(DRAPE_EDGE, false, 8);
  const body = rough([[-90, -90]].concat(edge, [[-90, 1070]]), { amp: 1.6, seed: 801, step: 5 });
  fillG(g, body, '#1A1428', { tex: 0.45, dir: Math.PI / 2, scale: 0.6 });
  g.save(); g.clip(body);
  // folds converge on the tie-back
  const tie = [100, 512];
  for (const [x, w, c, sd] of [[-30, 70, '#120E1D', 811], [52, 34, '#241C35', 812], [118, 46, '#120E1D', 813], [186, 30, '#261D37', 814], [236, 26, '#120E1D', 815]]) {
    fillG(g, rough(crPts([[x - w / 2, -90], [x + w / 2, -90], [lerp(x + w / 2, tie[0] + 6, 0.6), 300], [tie[0] + 4, tie[1] - 4], [tie[0] - 4, tie[1] - 4], [lerp(x - w / 2, tie[0] - 6, 0.6), 300]], true, 6), { amp: 2, seed: sd, step: 6 }), c, { tex: 0.35, dir: Math.PI / 2, scale: 0.6 });
  }
  for (const [x, w, c, sd] of [[-20, 60, '#120E1D', 821], [50, 26, '#251C36', 822]]) {
    fillG(g, rough(crPts([[tie[0] - 6, tie[1] + 10], [tie[0] + 6, tie[1] + 10], [x + w / 2 + 40, 900], [x + w / 2, 1070], [x - w / 2, 1070], [x - w / 2 + 30, 900]], true, 6), { amp: 2, seed: sd, step: 6 }), c, { tex: 0.35, dir: Math.PI / 2, scale: 0.6 });
  }
  g.restore();
  // trim along the inner edge (muted gold braid)
  const trim = []; const tr2 = [];
  for (let i = 0; i < edge.length; i++) { const a = edge[Math.max(0, i - 1)], b = edge[Math.min(edge.length - 1, i + 1)]; const tn = nrm(sub(b, a)); trim.push(add(edge[i], [tn[1], -tn[0]], 1)); tr2.push(add(edge[i], [tn[1], -tn[0]], 7)); }
  fillG(g, rough(trim.concat(tr2.reverse()), { amp: 0.8, seed: 830, step: 4 }), '#4C3C30', { tex: 0.3, dir: Math.PI / 2 });
  // tie-back cord + tassel
  fillG(g, rough(crPts([[-90, 492], [40, 494], [108, 500], [120, 516], [108, 530], [40, 528], [-90, 526]], true, 6), { amp: 1, seed: 831, step: 3 }), '#5E4B36', { tex: 0.35, dir: 0 });
  fillG(g, rough(crPts([[-90, 500], [60, 502], [112, 508], [60, 512], [-90, 510]], true, 6), { amp: 0.6, seed: 832, step: 3 }), '#7A6244', { tex: 0.2, dir: 0, alpha: 0.7 });
  fillG(g, rough(ellipsePts(114, 534, 9, 10, 14), { amp: 0.5, seed: 833 }), '#6B5640', { tex: 0.2 });
  fillG(g, rough(crPts([[106, 544], [122, 544], [128, 600], [100, 600]], true, 5), { amp: 1.2, seed: 834, step: 2 }), '#4E3D2F', { tex: 0.4, dir: Math.PI / 2, scale: 0.3 });
  fillG(g, rough([[104, 552], [124, 552], [124, 558], [104, 558]], { amp: 0.4, seed: 835 }), '#7A6244', { tex: 0.2 });
  g.restore();
}
const drapeSprite = () => sprite('lamps8_drape', DR.w * DR.s, DR.h * DR.s, paintDrape);
function drawDrape(ctx, cam, rimL) {
  const f = camFg(cam);
  // REF-screen px → fg world: P = REF + (Q − C) / REF.z
  const P0 = [REF.x + (DR.x0 - W / 2) / REF.z, REF.y + (DR.y0 - H / 2) / REF.z];
  const x0 = W / 2 + (P0[0] - f.x) * f.z, sc = f.z / REF.z;
  if (x0 + DR.w * sc < 0) return;   // fully off-frame
  ctx.save(); ctx.setTransform(sc, 0, 0, sc, x0, H / 2 + (P0[1] - f.y) * f.z);
  ctx.drawImage(drapeSprite(), 0, 0, DR.w, DR.h);
  // warm rim on the inner edge where the kandil light reaches it
  if (rimL > 0.02) {
    const e = crPts(DRAPE_EDGE, false, 8).map(([x, y]) => [x - DR.x0, y - DR.y0]);
    const l = [], r = [];
    for (let i = 0; i < e.length; i++) { const a = e[Math.max(0, i - 1)], b = e[Math.min(e.length - 1, i + 1)], tn = nrm(sub(b, a)); l.push(add(e[i], [tn[1], -tn[0]], 8)); r.push(add(e[i], [tn[1], -tn[0]], 15)); }
    fillG(ctx, rough(l.concat(r.reverse()), { amp: 0.8, seed: 840, step: 4 }), '#8A5A58', { tex: 0.2, alpha: 0.55 * rimL });
  }
  ctx.restore();
}

// ------------------------------------------------------------------ kandil drawing pieces (also re-used over the iris flood)
function drawKandilBody(ctx, K, a = 1) {
  ctx.save(); ctx.globalAlpha *= a; ctx.translate(K.grip[0], K.grip[1]); ctx.rotate(K.rot); ctx.translate(-K_GRIP[0], -K_GRIP[1]);
  ctx.drawImage(kandilSprite(), KSPR.x0, KSPR.y0, KSPR.w, KSPR.h); ctx.restore();
}
function drawKandilFlame(ctx, t, K) {
  // steady, calm flame (the lasting lamp): only a very slow, tiny sway; leans a little with the carry.
  // It sits on a short dark wick stub that rises out of the font's wick holder.
  const lean = 1.2 * noise1(t * 0.55, 3) - clamp(K.vel[0] * 0.008, -8, 8);
  drawFlame(ctx, K.noz[0], K.noz[1] + 7, 1, lean, true);
  const wb = K.W2([0, K_NOZ[1] + 1]), wt = K.W2([lean * 0.04, K_NOZ[1] - 4]);
  strokeG(ctx, [wb, wt], 3, '#3A2418', { tex: 0, taper: false });
}

// ------------------------------------------------------------------ main draw
export function draw(ctx, t) {
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  if (t < T.revA) { ctx.fillStyle = FLOOD; ctx.fillRect(0, 0, W, H); ctx.restore(); return; }
  if (t >= T.night) { ctx.drawImage(nightSprite(), 0, 0); ctx.restore(); return; }
  const cam = camOf(t), vis = visRect(cam);
  const K = kandilState(t), Cd = candleState(t);
  // the lantern's light stays perfectly steady (no swell on any word); as it is carried away behind the drape (out of
  // the room) its light goes with it, smoothly, so no light lingers without a visible source
  const kI = 1 - seg(t, 40.8, 41.02, E.inOutSine);
  const kOnScreen = K.flame[0] + 300 > vis[0] && K.flame[1] + 300 > vis[1];
  const srcs = [];
  if (kOnScreen && kI > 0.004) srcs.push({ c: K.flame, d0: K_D0, I: kI, ay: WALL_AY, lantern: true });
  if (Cd.I > 0.004) srcs.push({ c: Cd.flame, d0: C_D0, I: Cd.I, ay: WALL_AY });

  // 1) wall with the soft light falloff from each flame (wall + shelf top)
  drawLighting(ctx, cam, srcs);
  if (kOnScreen) drawCapShadow(ctx, cam, K, kI);
  setCam(ctx, cam);
  const restK = 1 - seg(K.s, 0, 60, smooth01);                           // lantern still standing on the ledge
  // 2) a thin, soft warm bounce on the ledge lip under each light (fades along its length)
  for (const s of srcs) {
    const k = s.I * clamp(1 - (LEDGE - s.c[1]) / 320); if (k <= 0.02) continue;
    const r = s.d0 * 1.5;
    for (const [f, a] of [[1, 0.25], [0.6, 0.3], [0.3, 0.35]]) fillG(ctx, rough([[s.c[0] - r * f, 990], [s.c[0] + r * f, 990], [s.c[0] + r * f * 0.9, 993.5], [s.c[0] - r * f * 0.9, 993.5]], { amp: 0.6, seed: 307 }), '#C98552', { tex: 0.2, alpha: a * k });
  }
  // 5) near arm — back layer (sleeves, palms/fingers under the objects)
  const fa = farArm(t, K), na = nearArm(t, Cd);
  if (na) drawArm(ctx, 'back', na.A, na.w, na.ang, -1, na.H, na.gk, srcs, false, 1300, -0.1, na.rel);
  // 6) candle stub + its flame (no glow, no halo: its light is the soft falloff on the wall and shelf)
  const Lc = Math.max(clamp(Cd.I) * 0.95, lightAt(Cd.cen, srcs.filter((s) => s.lantern)));
  drawCandle(ctx, t, Cd, Lc, K.u < 0.15 ? 1 : -1);
  drawFlame(ctx, Cd.wick[0], Cd.wick[1], Cd.fs, 2.5 * noise1(t * 2.2, 8) + Cd.wv * 12 * Math.sin(t * 13.1) * (0.6 + 0.4 * Math.cos(t * 5.3)) + Cd.gut * 7 * noise1(t * 9.7, 12) - clamp(Cd.vel[0] * 0.014, -12, 12), false, 0.8);
  if (Cd.ember > 0.01) {
    fillG(ctx, polyPath(ellipsePts(Cd.wick[0] + 1.5, Cd.wick[1] - 6, 3, 2.6, 10)), '#C8582E', { tex: 0, alpha: Cd.ember });
    fillG(ctx, polyPath(ellipsePts(Cd.wick[0] + 1.3, Cd.wick[1] - 6.4, 1.4, 1.2, 8)), '#F0A060', { tex: 0, alpha: Cd.ember });
  }
  // 7) lantern (fully present and lit from the first revealed frame; no glow or bloom around it)
  if (kOnScreen) {
    if (restK > 0.01) fillG(ctx, polyPath(ellipsePts(KP[0], KP[1] + 1, 64, 7, 30)), '#120E18', { tex: 0, alpha: 0.5 * restK });
    drawKandilBody(ctx, K);
    drawKandilFlame(ctx, t, K);
  }
  // 8) arms — far arm entirely over the lantern (the fist closes over the ring's top bar, the ring hangs below it);
  //    near arm front layer (thumb over the saucer rim)
  if (fa) { drawArm(ctx, 'back', fa.A, fa.w, fa.ang, 1, fa.H, fa.gk, srcs, true, 1200, 0, 0, fa.E); drawArm(ctx, 'front', fa.A, fa.w, fa.ang, 1, fa.H, fa.gk, srcs, true, 1200); }
  if (na) drawArm(ctx, 'front', na.A, na.w, na.ang, -1, na.H, na.gk, srcs, false, 1300, 0, na.rel);
  // 9) swap arrows (⇄): lantern out — up and away to the upper left (below its path, clear of the arm); candle in — low arc along the ledge into its place
  const arrA = 1 - seg(t, 40.3, 40.5, E.inOutSine);                    // gone before the moving dial reaches the out-arrow
  drawArrow(ctx, [[498, 886], [460, 768], [352, 692], [196, 674]], seg(t, 39.72, 40.1, E.inOutCubic), arrA, 900);   // runs just below the lantern's carry path
  drawArrow(ctx, [[298, 1010], [362, 1046], [470, 1046], [530, 1008]], seg(t, 39.82, 40.2, E.inOutCubic), arrA, 950);
  // 10) smoke of the candle
  drawSmoke(ctx, t, Cd.wick);
  // 11) foreground drape (parallax)
  { const f = camFg(cam); const edgeW = [REF.x + (150 - W / 2) / REF.z, REF.y + (420 - H / 2) / REF.z];
    drawDrape(ctx, cam, lightAt(edgeW, srcs.filter((s) => s.lantern))); }

  // 12) screen space: sink to night; at the start a plain full-frame crossfade from the flat flood (no shape, no centre)
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const nk = seg(t, T.nightA, T.night, E.inOutSine);
  if (nk > 0) { ctx.globalAlpha = nk; ctx.drawImage(nightSprite(), 0, 0); ctx.globalAlpha = 1; }
  const fa0 = 1 - seg(t, T.revA, T.revB, E.inOutSine);
  if (fa0 > 0) { ctx.globalAlpha = fa0; ctx.fillStyle = FLOOD; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1; }
  ctx.restore();
}
// debug hooks for offline kinematics checks (pure math; not used by the renderer)
export const __dbg = { kandilState, candleState, camOf, toScreen, KPATH, farArm, nearArm };
